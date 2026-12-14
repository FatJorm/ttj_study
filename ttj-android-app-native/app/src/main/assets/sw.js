"use strict";

const CACHE_NAME = "ttj-study-v13";
const APP_SHELL = [
  "./",
  "./index.html",
  "./styles.css",
  "./app.js",
  "./manifest.webmanifest",
  "./modules.json",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./images/atc-4h.png",
  "./images/atc-a-bortflyttning.png",
  "./images/atc-forindikator.png",
  "./images/atc-overhastighet.png",
  "./images/atc-p-bortflyttning.png",
  "./images/atc-vaxlingslage.png",
  "./images/handsignaler-overblick.png",
  "./images/signaltavlor-overblick.png",
  "./images/huvuddvargsignal-felaktig.png",
  "./images/huvudsignal-stopp.png",
  "./images/huvudsignal-kor.png",
  "./images/dvargsignal-stopp.png",
  "./images/skyddsstopplykta.png",
  "./images/slutpunktsstopplykta.png",
  "./images/brosignal-stopp.png",
  "./images/brosignal-passera.png",
  "./images/skredvarningsstopplykta.png",
  "./images/forsignal-vanta-kor.png",
  "./images/riktningssignal.png",
  "./images/vsignal-stopp.png",
  "./images/vforsignal-passera.png",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    fetch("./modules.json")
      .then((response) => {
        if (!response.ok) throw new Error("Could not load TTJ module catalog.");
        return response.json();
      })
      .then((catalog) => caches.open(CACHE_NAME).then((cache) =>
        cache.addAll([
          ...APP_SHELL,
          ...catalog.modules.map((module) => module.file),
        ])
      ))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(
        keys.filter((key) =>
          (key.startsWith("ttj-study-") || key.startsWith("ttj-8hm-study-")) &&
          key !== CACHE_NAME
        )
          .map((key) => caches.delete(key))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return;
  const requestUrl = new URL(event.request.url);
  if (requestUrl.origin !== self.location.origin) return;

  event.respondWith(
    caches.match(event.request).then((cached) => {
      if (cached) return cached;
      return fetch(event.request).then((response) => {
        if (response.ok) {
          const copy = response.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
        }
        return response;
      });
    })
  );
});
