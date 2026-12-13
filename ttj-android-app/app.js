"use strict";

const CATALOG_URL = "./modules.json";
const STORAGE_PREFIX = "ttj-study-progress-v2:";
const MARKED_STORAGE_KEY = "ttj-study-marked-v1";

const elements = {
  appTitle: document.querySelector("#app-title"),
  appSubtitle: document.querySelector("#app-subtitle"),
  back: document.querySelector("#back-button"),
  count: document.querySelector("#question-count"),
  source: document.querySelector("#question-source"),
  progressTrack: document.querySelector("#progress-track"),
  progressFill: document.querySelector("#progress-fill"),
  questionNumber: document.querySelector("#question-number"),
  question: document.querySelector("#question-label"),
  answerPanel: document.querySelector("#answer-panel"),
  answer: document.querySelector("#answer-text"),
  questionImage: document.querySelector("#question-image"),
  revealButton: document.querySelector("#reveal-button"),
  revealLabel: document.querySelector("#reveal-label"),
  previous: document.querySelector("#previous-button"),
  next: document.querySelector("#next-button"),
  moduleScreen: document.querySelector("#module-screen"),
  moduleList: document.querySelector("#module-list"),
  moduleSearch: document.querySelector("#module-search"),
  moduleTotal: document.querySelector("#module-total"),
  studyScreen: document.querySelector("#study-screen"),
  toast: document.querySelector("#toast"),
  markButton: document.querySelector("#mark-button"),
};

let modules = [];
let activeModule = null;
let questions = [];
let order = [];
let position = 0;
let toastTimer;
let markedQuestions = readMarkedQuestions();

function readMarkedQuestions() {
  try {
    const saved = JSON.parse(localStorage.getItem(MARKED_STORAGE_KEY));
    return new Set(Array.isArray(saved) ? saved.filter((item) => typeof item === "string") : []);
  } catch {
    localStorage.removeItem(MARKED_STORAGE_KEY);
    return new Set();
  }
}

function saveMarkedQuestions() {
  try {
    localStorage.setItem(MARKED_STORAGE_KEY, JSON.stringify([...markedQuestions]));
  } catch {
    showToast("Kunde inte spara markerade frågor på den här enheten.");
  }
}

function questionKey(moduleId, questionNumber) {
  return `${moduleId}:${questionNumber}`;
}

function expandTabs(value) {
  let result = "";
  let column = 0;
  for (const character of value) {
    if (character === "\t") {
      const spaces = 4 - (column % 4);
      result += " ".repeat(spaces);
      column += spaces;
    } else {
      result += character;
      column += 1;
    }
  }
  return result;
}

function parseQuestionFile(text, moduleTitle) {
  const records = [];
  let current = null;
  const lines = text.replace(/^\uFEFF/, "").split(/\r?\n/);

  function saveCurrent() {
    if (!current) return;
    if (current.answers.length === 0) {
      throw new Error(`Fråga ${current.number} saknar facit i modulen ${moduleTitle}.`);
    }
    const answers = current.answers.map(({ answer, details }) =>
      details.length ? `${answer} (${details.join("; ")})` : answer
    );
    records.push({
      number: current.number,
      prompt: current.prompt,
      answer: answers.join(" • "),
      image: current.image,
      moduleId: moduleTitle.id,
      moduleCode: moduleTitle.code,
    });
  }

  for (const line of lines) {
    const indentation = line.match(/^[ \t]*/)[0];
    const indentWidth = expandTabs(indentation).length;
    const content = line.slice(indentation.length);
    const questionMatch = content.match(/^(\d+)\.\s+(.+?)\s*$/);

    if (questionMatch && indentWidth <= 4) {
      saveCurrent();
      current = {
        number: Number(questionMatch[1]),
        prompt: questionMatch[2].trim(),
        indentWidth,
        answers: [],
        currentAnswer: null,
        image: null,
      };
      continue;
    }
    if (!current || !content) continue;

    const imageMatch = content.match(/^\[image:\s*([a-z0-9_.-]+)\|([^\]]+)\]\s*$/i);
    if (imageMatch && indentWidth > current.indentWidth) {
      current.image = { file: imageMatch[1], alt: imageMatch[2].trim() };
      continue;
    }

    const answerMatch = content.match(/^([a-z])\.\s+(.+?)\s*$/i);
    const answerIndent = current.indentWidth + 4;
    if (answerMatch && indentWidth === answerIndent) {
      const answer = { answer: answerMatch[2].trim(), details: [] };
      current.answers.push(answer);
      current.currentAnswer = answer;
    } else if (indentWidth > answerIndent && current.currentAnswer) {
      const nestedMatch = content.match(/^(?:[a-z]+|\d+)\.\s+(.+?)\s*$/i);
      current.currentAnswer.details.push((nestedMatch ? nestedMatch[1] : content).trim());
    }
  }

  saveCurrent();
  if (records.length !== moduleTitle.questionCount) {
    throw new Error(
      `${moduleTitle.title}: väntade ${moduleTitle.questionCount} frågor, hittade ${records.length}.`
    );
  }
  return records;
}

function progressKey(moduleId) {
  return `${STORAGE_PREFIX}${moduleId}`;
}

function readProgress(module) {
  try {
    const saved = JSON.parse(localStorage.getItem(progressKey(module.id)));
    if (
      saved &&
      Array.isArray(saved.order) &&
      saved.order.length === module.questionCount &&
      new Set(saved.order).size === module.questionCount &&
      saved.order.every((index) => Number.isInteger(index) && index >= 0 && index < module.questionCount) &&
      Number.isInteger(saved.position) &&
      saved.position >= 0 &&
      saved.position < module.questionCount
    ) {
      order = saved.order;
      position = saved.position;
      return true;
    }
  } catch {
    localStorage.removeItem(progressKey(module.id));
  }
  return false;
}

function saveProgress() {
  if (!activeModule) return;
  try {
    localStorage.setItem(progressKey(activeModule.id), JSON.stringify({ order, position }));
  } catch {
    showToast("Kunde inte spara din position på den här enheten.");
  }
}

function currentQuestion() {
  return questions[order[position]];
}

function renderModuleList(filter = "") {
  const query = filter.trim().toLocaleLowerCase("sv");
  const markedModule = {
    id: "__marked__",
    code: "★",
    title: "Markerade",
    subtitle: "Dina extra viktiga frågor",
    questionCount: markedQuestions.size,
  };
  const catalogModules = [markedModule, ...modules];
  const visibleModules = catalogModules.filter((module) =>
    `${module.code} ${module.title} ${module.subtitle}`.toLocaleLowerCase("sv").includes(query)
  );
  elements.moduleTotal.textContent = query
    ? `${visibleModules.length} av ${catalogModules.length} moduler`
    : `${catalogModules.length} moduler · ${modules.reduce((sum, module) => sum + module.questionCount, 0)} frågor`;
  elements.moduleList.replaceChildren();

  if (!visibleModules.length) {
    const empty = document.createElement("p");
    empty.className = "empty-modules";
    empty.textContent = "Inga moduler matchar sökningen.";
    elements.moduleList.append(empty);
    return;
  }

  const fragment = document.createDocumentFragment();
  for (const module of visibleModules) {
    const button = document.createElement("button");
    button.className = "module-item";
    button.type = "button";
    button.dataset.moduleId = module.id;

    const code = document.createElement("span");
    code.className = "module-code";
    code.textContent = module.code;

    const copy = document.createElement("span");
    copy.className = "module-item-copy";
    const title = document.createElement("span");
    title.className = "module-title";
    title.textContent = module.title;
    const meta = document.createElement("span");
    meta.className = "module-meta";
    const progress = readSavedModuleProgress(module);
    meta.textContent = progress
      ? `${module.subtitle} · fortsätt vid fråga ${progress.position + 1} av ${module.questionCount}`
      : `${module.subtitle} · ${module.questionCount} frågor`;
    copy.append(title, meta);

    const chevron = document.createElement("span");
    chevron.className = "module-chevron";
    chevron.setAttribute("aria-hidden", "true");
    chevron.textContent = "›";
    button.append(code, copy, chevron);
    fragment.append(button);
  }
  elements.moduleList.append(fragment);
}

function readSavedModuleProgress(module) {
  try {
    const saved = JSON.parse(localStorage.getItem(progressKey(module.id)));
    if (
      saved &&
      Array.isArray(saved.order) &&
      saved.order.length === module.questionCount &&
      new Set(saved.order).size === module.questionCount &&
      saved.order.every((index) => Number.isInteger(index) && index >= 0 && index < module.questionCount) &&
      Number.isInteger(saved.position) &&
      saved.position >= 0 &&
      saved.position < module.questionCount
    ) return { ...saved, position: saved.position };
  } catch {
    localStorage.removeItem(progressKey(module.id));
  }
  return null;
}

function renderQuestion() {
  const question = currentQuestion();
  const progress = position + 1;

  elements.count.textContent = `Fråga ${progress} av ${questions.length}`;
  elements.source.textContent = `Modul ${question.moduleCode || activeModule.code} · nr ${question.number}`;
  elements.questionNumber.textContent = `FRÅGA ${String(question.number).padStart(3, "0")}`;
  elements.question.textContent = question.prompt;
  elements.answer.textContent = question.answer;
  if (question.image) {
    elements.questionImage.hidden = false;
    elements.questionImage.src = `./images/${question.image.file}`;
    elements.questionImage.alt = question.image.alt;
  } else {
    elements.questionImage.hidden = true;
    elements.questionImage.removeAttribute("src");
    elements.questionImage.alt = "";
  }
  elements.answerPanel.hidden = true;
  elements.revealButton.setAttribute("aria-expanded", "false");
  elements.revealLabel.textContent = "Visa svar";
  elements.revealButton.querySelector(".reveal-icon").textContent = "＋";
  elements.previous.disabled = position === 0;
  elements.next.innerHTML = position === questions.length - 1
    ? 'Avsluta <span aria-hidden="true">→</span>'
    : 'Nästa fråga <span aria-hidden="true">→</span>';
  elements.progressFill.style.width = `${(progress / questions.length) * 100}%`;
  elements.progressTrack.setAttribute("aria-valuemax", String(questions.length));
  elements.progressTrack.setAttribute("aria-valuenow", String(progress));
  const key = questionKey(question.moduleId || activeModule.id, question.number);
  const isMarked = markedQuestions.has(key);
  elements.markButton.setAttribute("aria-pressed", String(isMarked));
  elements.markButton.classList.toggle("marked", isMarked);
  const markLabel = isMarked ? "Ta bort markering" : "Markera som viktig";
  elements.markButton.setAttribute("aria-label", markLabel);
  elements.markButton.title = markLabel;
  elements.markButton.querySelector(".mark-icon").textContent = isMarked ? "★" : "☆";
  saveProgress();
}

function showToast(message) {
  elements.toast.textContent = message;
  elements.toast.classList.add("visible");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => elements.toast.classList.remove("visible"), 2400);
}

function revealAnswer() {
  const expanded = elements.revealButton.getAttribute("aria-expanded") === "true";
  elements.answerPanel.hidden = expanded;
  elements.revealButton.setAttribute("aria-expanded", String(!expanded));
  elements.revealLabel.textContent = expanded ? "Visa svar" : "Dölj svar";
  elements.revealButton.querySelector(".reveal-icon").textContent = expanded ? "＋" : "−";
}

function renderModuleScreen() {
  activeModule = null;
  elements.appTitle.textContent = "TTJ";
  elements.appSubtitle.textContent = "Välj modul att studera";
  elements.back.hidden = true;
  elements.studyScreen.hidden = true;
  elements.moduleScreen.hidden = false;
  renderModuleList(elements.moduleSearch.value);
}

window.TTJNavigateBack = () => {
  if (elements.studyScreen.hidden) return false;
  renderModuleScreen();
  return true;
};

async function selectModule(moduleId) {
  if (moduleId === "__marked__") {
    await selectMarkedModule();
    return;
  }
  const module = modules.find((item) => item.id === moduleId);
  if (!module) return;

  try {
    const text = window.TTJAndroid && typeof window.TTJAndroid.getModuleText === "function"
      ? window.TTJAndroid.getModuleText(module.id)
      : await fetchModuleText(module);
    activeModule = module;
    questions = parseQuestionFile(text, module);
    const resumed = readProgress(module);
    if (!resumed) {
      order = Array.from({ length: questions.length }, (_, index) => index);
      position = 0;
    }
    elements.appTitle.textContent = `TTJ ${module.code}`;
    elements.appSubtitle.textContent = module.title;
    elements.back.hidden = false;
    elements.moduleScreen.hidden = true;
    elements.studyScreen.hidden = false;
    renderQuestion();
    if (resumed) showToast("Din senaste position i modulen har återställts.");
  } catch (error) {
    showToast(error instanceof Error ? error.message : String(error));
    console.error("Could not load module:", module.id, error);
  }
}

async function selectMarkedModule() {
  if (!markedQuestions.size) {
    showToast("Du har inga markerade frågor ännu.");
    return;
  }

  try {
    const marked = [];
    for (const module of modules) {
      const text = window.TTJAndroid && typeof window.TTJAndroid.getModuleText === "function"
        ? window.TTJAndroid.getModuleText(module.id)
        : await fetchModuleText(module);
      for (const question of parseQuestionFile(text, module)) {
        if (markedQuestions.has(questionKey(module.id, question.number))) {
          marked.push(question);
        }
      }
    }

    activeModule = {
      id: "__marked__",
      code: "★",
      title: "Markerade",
      subtitle: "Dina extra viktiga frågor",
      questionCount: marked.length,
    };
    questions = marked;
    order = Array.from({ length: marked.length }, (_, index) => index);
    position = 0;
    elements.appTitle.textContent = "TTJ";
    elements.appSubtitle.textContent = "Markerade frågor";
    elements.back.hidden = false;
    elements.moduleScreen.hidden = true;
    elements.studyScreen.hidden = false;
    renderQuestion();
  } catch (error) {
    showToast(error instanceof Error ? error.message : String(error));
  }
}

function toggleMarkQuestion() {
  const question = currentQuestion();
  if (!question) return;
  const key = questionKey(question.moduleId || activeModule.id, question.number);
  if (markedQuestions.has(key)) {
    markedQuestions.delete(key);
  } else {
    markedQuestions.add(key);
  }
  saveMarkedQuestions();
  if (activeModule.id === "__marked__" && !markedQuestions.has(key)) {
    questions.splice(position, 1);
    order = Array.from({ length: questions.length }, (_, index) => index);
    if (!questions.length) {
      renderModuleScreen();
      showToast("Markerad fråga borttagen.");
      return;
    }
    position = Math.min(position, questions.length - 1);
  }
  renderQuestion();
  renderModuleList(elements.moduleSearch.value);
  showToast(markedQuestions.has(key) ? "Frågan markerad som viktig." : "Markeringen borttagen.");
}

async function fetchModuleText(module) {
  const response = await fetch(module.file);
  if (!response.ok) throw new Error(`Kunde inte läsa modulen ${module.title} (${response.status}).`);
  return response.text();
}

function moveBy(amount) {
  const nextPosition = position + amount;
  if (nextPosition < 0) return;
  if (nextPosition >= questions.length) {
    const completedTitle = activeModule.title;
    renderModuleScreen();
    showToast(`${completedTitle} är genomgången.`);
    return;
  }
  position = nextPosition;
  renderQuestion();
}

async function loadCatalog() {
  if (window.TTJAndroid && typeof window.TTJAndroid.getModuleCatalog === "function") {
    return JSON.parse(window.TTJAndroid.getModuleCatalog()).modules;
  }
  const response = await fetch(CATALOG_URL);
  if (!response.ok) throw new Error(`Kunde inte läsa modullistan (${response.status}).`);
  const catalog = await response.json();
  return catalog.modules;
}

async function startApp() {
  try {
    modules = await loadCatalog();
    if (!Array.isArray(modules) || !modules.length) throw new Error("Modullistan är tom.");
    renderModuleList();
    renderModuleScreen();
  } catch (error) {
    elements.moduleTotal.textContent = "Det gick inte att läsa in modulerna.";
    elements.moduleList.textContent = error instanceof Error ? error.message : String(error);
    elements.moduleList.classList.add("empty-modules");
  }
}

elements.revealButton.addEventListener("click", revealAnswer);
elements.markButton.addEventListener("click", toggleMarkQuestion);
elements.previous.addEventListener("click", () => moveBy(-1));
elements.next.addEventListener("click", () => moveBy(1));
elements.back.addEventListener("click", renderModuleScreen);
elements.moduleSearch.addEventListener("input", () => renderModuleList(elements.moduleSearch.value));
elements.moduleList.addEventListener("click", (event) => {
  const button = event.target.closest("[data-module-id]");
  if (button) selectModule(button.dataset.moduleId);
});
document.addEventListener("keydown", (event) => {
  if (elements.studyScreen.hidden) return;
  if (event.altKey && event.key === "ArrowLeft") moveBy(-1);
  if (event.altKey && event.key === "ArrowRight") moveBy(1);
  if (event.key === "Escape") renderModuleScreen();
});

if ("serviceWorker" in navigator && !window.TTJAndroid) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("./sw.js").catch((error) => {
      console.error("Service worker registration failed:", error);
    });
  });
}

startApp();
