from pathlib import Path
import json
import re

ROOT = Path.cwd()

banks = {
    "05-blanketter": """Modul 5 – Blanketter (giltig från 1 juni 2025)
1. Vad är syftet med modulens blanketter och vad är obligatoriskt?
	a. De kan användas för skriftliga meddelanden.
	b. Blankettens innehåll är obligatoriskt, men presentationssättet är inte.
2. Vad gäller om blanketternas illustrationer inte kan läsas i källtextuttaget?
	a. Följ den aktuella blanketten; dra inte slutsatser om oläsliga fält.
3. Vad används blankett 21 till?
	a. Passage av signal i ”stopp”.
4. Vilka ändamål täcker blankett 22?
	a. Säkerhetsorder.
	b. Begäran om hjälpfordon.
	c. Körplan.
5. Vilka ändamål täcker blankett 26 och vad framgår om dess utformning?
	a. Uppgift till förare för ej resandetåg.
	b. Den har framsida och baksida.
6. Vad är blankett 27 avsedd för?
	a. Uppgift till förare för resandetåg.
7. Vilken blankett är en checklista för evakuering?
	a. Blankett 28 – Checklista vid evakuering av tåg.
8. Vad används blankett 29 till?
	a. Körplan för spärrfärd; den består av framsida och baksida.
9. Vad används blanketterna 30 och 31 till?
	a. Blankett 30 är arbetsplan och har framsida och baksida.
	b. Blankett 31 är dispositionsplan och har framsida och baksida.
10. Vad betyder hel tid i exemplen med datum och klockslag?
	a. Skyddet eller spärrfärden pågår sammanhängande från starttid på första angivna dagen till sluttid på sista dagen.
11. Vad betyder delad tid i exemplen?
	a. Tidsintervallet gäller separat varje angiven dag, exempelvis 22.00–05.00 natt för natt.
12. Vad ska läsaren skilja mellan hel och delad tid vid planering?
	a. Hel tid är en obruten period över datumintervallet; delad tid upprepas varje dag enligt angivna tider och dagalternativ.
13. Vilka sex ändamål anges i innehållsförteckningen för ETCS-samlingsblanketten?
	a. Stoppassagemedgivande – tillstånd att passera EOA.
	b. Tillstånd att fortsätta efter driftläge ”Nödstopp”.
	c. Order om att stå stilla.
	d. Upphävande av order.
	e. Order om att köra med nedsatt hastighet.
	f. Tillstånd att starta i driftläge ”särskilt ansvar” efter aktivering.
14. Vilken blankett hör till order om passage av signal i stopp i den generella blankettförteckningen?
	a. Blankett 21.
15. Vilken blankett kan användas som stöd inför samråd om evakuering?
	a. Checklista vid evakuering av tåg, blankett 28.
16. Vilka av blanketterna avser specifikt planering av spärrfärd, arbete respektive disposition?
	a. 29: körplan för spärrfärd; 30: arbetsplan; 31: dispositionsplan.
17. Är sättet att presentera blankettinnehållet reglerat som obligatoriskt?
	a. Nej. Innehållet är obligatoriskt, presentationen är inte det.
18. Vilken period omfattar hel tid 22.00–05.00 måndag–fredag i exemplet?
	a. Från måndag 22.00 till fredag 05.00 utan dagliga avbrott.
""",
    "06-fara-och-olycka": """Modul 6 – Fara och olycka (giltig från 1 juni 2025)
1. Hur definieras fara, olycka och evakuering?
	a. Fara är en uppmärksammad risk för händelse som kan skada människor, miljö eller egendom.
	b. Olycka är en inträffad händelse som skadar människor, miljö eller egendom.
	c. Evakuering innebär att resande oplanerat lämnar tåget på annan plats än plattform.
2. Vem avses med ”föraren eller tillsyningsmannen” i modulen?
	a. Föraren vid tågfärd; tillsyningsmannen vid spärrfärd eller växling.
	b. Föraren vid spärrfärd eller växling ska så långt möjligt hjälpa tillsyningsmannen.
3. Vad är huvudregeln när fara upptäcks?
	a. Trafiken stoppas så snart som möjligt.
	b. Vid överhängande livsfara, risk för allvarlig personskada eller omfattande egendomsskada får ofrånkomliga åtgärder vidtas även om de strider mot trafikbestämmelser.
	c. Nödstoppskommando får inte återtas förrän orsaken är borta.
4. Vad gör föraren/tillsyningsmannen om kontaktledningen blir spänningslös och spänningen inte snart återkommer?
	a. Sänker till halv siktfart och stannar på lämplig plats.
	b. Väljer om möjligt plats som inte spärrar plankorsning och där resande kan evakueras.
	c. Kontaktar tågklareraren om orsak och fortsatta åtgärder.
5. Vad gäller när hjulskada eller främmande föremål på banan upptäcks?
	a. Den som upptäcker faran kontaktar tågklareraren.
	b. Tågklareraren stoppar om möjligt trafiken och underrättar föraren om stopporsaken.
6. Vilka miniminivåer ska infrastrukturförvaltarens regler om hjulskador omfatta?
	a. Gränsvärden för hjulskador som kräver åtgärd.
	b. Gränsvärden för hjulskadedetektorlarm som kräver åtgärd.
	c. Åtgärder när gränsvärden överskrids.
7. Vad ska järnvägsföretagets kompletterande hjulskaderegler ange?
	a. Åtgärder vid överskridet gränsvärde för hjulskada eller detektorlarm.
8. När ska infrastrukturförvaltaren avsyna banan?
	a. När ett större föremål kan finnas på spåret.
	b. Efter att fordon med hjulringsbrott gått på sträckan.
	c. När infrastrukturförvaltarens regler kräver det.
9. Vilken order gäller medan banan avsynas efter fara?
	a. Tågklareraren orderger berörda färder högst 40 km/tim tills avsyning är klar och aktiverar om möjligt teknisk hastighetsnedsättning.
10. Vad gör föraren/tillsyningsmannen som hittar banfel eller hinder som kan orsaka olycka?
	a. Stannar färden omedelbart och kontaktar tågklareraren.
	b. Vid fara för intilliggande spår sänds nödmeddelande, blinkande frontljus tänds om möjligt och spårledningen kortsluts.
	c. Ansvarar för hindertavlor cirka 400 m framför och bakom området enligt regeln.
11. Hur hanteras ett banfel som bedöms kunna passeras i minst 40 km/tim?
	a. Upptäckaren kontaktar tågklareraren omedelbart och uppger bedömningen.
	b. Tågklareraren orderger berörda färder högst 40 km/tim, aktiverar om möjligt teknisk nedsättning och meddelar infrastrukturförvaltaren.
12. Vad görs om felstället inte bedöms kunna passeras i 40 km/tim?
	a. Tågklareraren stoppar trafiken, avspärrar spåret och meddelar infrastrukturförvaltaren.
13. Vem kontrollerar spåranläggningen och beslutar om avhjälpande?
	a. Infrastrukturförvaltaren kontrollerar; om omedelbar åtgärd behövs ordnas A-skydd eller spärrfärd.
	b. Vid behov av hastighetsnedsättning samarbetar infrastrukturförvaltaren och tågklareraren om ordergivning.
14. När får egenskydd användas?
	a. Vid oplanerad utvändig fordonskontroll/åtgärd som kräver att personal går in i säkerhetszonen för annat trafikerat huvudspår.
	b. Endast tågfärd och spärrfärd i system H och E2 får använda reglerna.
15. Hur avgränsas egenskyddets spår och sida?
	a. Föraren/tillsyningsmannen kontaktar tågklareraren innan fordonet lämnas.
	b. Parterna beslutar gemensamt om vänster, höger eller båda sidor sett i färdriktningen; för spärrfärd på linjen kan upp-/nedspår anges.
16. Vilken ordningsföljd gäller innan egenskydd kan börja?
	a. Tågklareraren avspärrar området och dokumenterar åtgärden.
	b. Föraren/tillsyningsmannen kortsluter spårledning på berörda spår och meddelar tågklareraren.
	c. Tågklareraren kontrollerar rätt spår och meddelar att egenskydd får börja.
17. Hur avslutas egenskydd och när ska det avslutas före annan hjälp?
	a. Ta bort kontaktdonen, anmäl avslut; tågklareraren dokumenterar och häver avspärrningen.
	b. Egenskyddet avslutas innan hjälpfordon begärs eller evakuering börjar om fordonssättet inte kan föras från platsen.
18. Vilka grundåtgärder ska vidtas vid olycka?
	a. Larma tågklareraren omedelbart och förebygg ytterligare olyckor.
	b. Infrastrukturförvaltaren ordnar A-skydd i den omfattning som behövs; farligt gods regleras i RID/RID-S.
19. Vad ska göras vid olycka som kan hota intilliggande spår?
	a. Nödmeddelande, om möjligt blinkande frontljus och kortslutning av spårledning på intilliggande spår.
	b. Larma tågklareraren, sätt upp hindertavlor cirka 400 m framför och bakom området, förebygg skada från elledning och lämna närmare uppgifter.
20. Vad gäller om fordon brinner med spridningsrisk?
	a. Om möjligt skiljs det brinnande fordonet från övriga och säkras mot rullning.
21. Vad gäller när en person blivit eller kan ha blivit påkörd?
	a. Den berörda färden stoppas omgående.
	b. Alla andra färder förbi platsen stoppas tills undersökning och åtgärder är klara.
22. Vad ansvarar tågklareraren för vid olycka?
	a. Avspärrar alla berörda huvudspår på bevakningssträckan eller driftplatsen.
	b. Underrättar räddningstjänsten vid behov.
23. Vem har övergripande ansvar vid evakuering?
	a. Föraren, med eventuella uppgiftsfördelningar enligt järnvägsföretagets regler.
24. Vad krävs före beslut om organiserad evakuering?
	a. Föraren samråder med tågklareraren om var, när och hur; checklistan i modul 5 används som stöd.
	b. Tågklareraren avspärrar spår där resande kan vistas/passera och meddelar när evakuering kan börja.
25. Vad får ske om tågklareraren inte kan nås inför organiserad evakuering?
	a. Evakuering får ske endast vid akut fara; föraren gör upprepade kontaktförsök.
26. Vad gäller om evakueringen går till ett annat tåg eller trafik kan gå på annat spår?
	a. Evakuering till annat tåg börjar först när det tåget stannat.
	b. Om trafik på oberört spår är möjlig orderges högst 40 km/tim; teknisk hastighetsnedsättning aktiveras om möjligt.
27. Vilka extra regler gäller vid evakuering i tunnel?
	a. Föraren ser till att tunnelbelysningen är tänd.
	b. Föraren informerar resande om förloppet och förebygger skada från elledning.
28. Hur hanteras risk att resande under evakuering kommer ut på intilliggande spår?
	a. Kortslut i första hand spårledning på spår som resande korsar och om möjligt spår där de annars kan vistas.
	b. Informera resande om risken för tåg på intilliggande spår.
29. Vilka säkerhetsvillkor gäller vid nedriven kontaktledning?
	a. Eldriftingenjören bekräftar frånkoppling; föraren lämnar inte fordonet före klartecken.
	b. Kontrollera ledningens läge framåt och bakåt och vindpåverkan i samråd med eldrift.
	c. Välj evakueringsväg bort från nedfallsplatsen; håll 4 m avstånd tills arbetsjordning utförts.
30. Hur avslutas en evakuering?
	a. Föraren försäkrar sig om att alla resande lämnat spårområdet, upphäver kortslutning och meddelar avslut.
	b. Tågklareraren dokumenterar avslutet och häver avspärrningen.
31. Vad innebär spontanevakuering och hur ska den förebyggas?
	a. Resande lämnar tåget utan förarens medgivande; föraren uppmanar dem att stanna och upprepar varför tåget står stilla och varför spåret är farligt.
32. Vad görs om spontanevakuering ändå sker?
	a. Tänd tunnelbelysning om tillämpligt och kontakta tågklareraren; vid utebliven kontakt kontakta trafikledning eller räddningstjänst.
	b. Förebygg elskada; om intilliggande spår hotas tänd blinkande frontljus om möjligt och kortslut berörda spårledningar om möjligt.
33. När får tågklareraren häva avspärrning efter spontanevakuering?
	a. När föraren anmält evakueringen avslutad och tågklareraren dokumenterat avslutet; avslut sker som vid organiserad evakuering.
""",
    "07-vagvakt": """Modul 7 – Vägvakt (giltig från 1 juni 2025)
1. Vad reglerar modul 7 och när kan vägvakt behövas?
	a. Vägvakt och arbete som påverkar vägskyddsanläggning.
	b. Vid fel på anläggning, påverkande arbete eller tillfälligt behov, exempelvis ökad vägtrafik vid annars obevakad korsning.
2. Hur varnar vägvakten vägtrafikanter?
	a. Med röd flagga eller lampa med rött sken enligt vägmärkesförordningen.
3. Kan fler än en vägvakt krävas och vem ansvarar för tågklarerarkontakt?
	a. Infrastrukturförvaltarens regler kan kräva flera vägvakter; en av dem ansvarar för kontakten med tågklareraren.
4. Vad ska tågklareraren göra när fel på vägskyddsanläggning rapporteras?
	a. Genast anmäla felet till infrastrukturförvaltaren.
	b. Infrastrukturförvaltaren ordnar vägvakt; vid akut fel ska vägvakten komma så snart som möjligt.
	c. Tågfärder och spärrfärder orderges om anläggningsfelet.
5. Var ska åtgärder vid arbete som påverkar vägskydd anges?
	a. I arbetsplan för A-skydd/S-skydd, dispositionsarbetsplan eller spärrfärdens körplan.
6. När behövs vägvakt vid arbete som påverkar anläggning?
	a. När rörelse korsar vägen utan att anläggningen kan varna, eller den varnar när ingen rörelse ska korsa.
	b. Om FK-låda finns ska den användas; kan anläggningen inte kopplas från med FK-låda ska korsningen bevakas av vägvakt.
7. Vad gäller om en anläggning skyddar flera huvudspår men arbetet berör endast några?
	a. Tågklareraren orderger tågfärder och spärrfärder på trafikerade spår som vid felaktig anläggning.
8. Vilka samtliga villkor måste vara uppfyllda för att vägvakt inte ska behövas enligt undantaget?
	a. Anläggningen har bommar; vägen korsar endast ett huvudspår; den ligger inom A-skyddsområde/spärrfärdssträcka på linje eller obevakad driftplats.
	b. Tillsyningsmannen säkrar bommar upplyfta, täcker ljussignaler mot väg, stoppar ljudsignalering och underrättar berörda spärrfärdstillsyningsmän vid samråd.
	c. Anläggningen återställs innan A-skydd eller spärrfärd anmäls avslutad.
9. Vad gör vägvakten när hen anlänt till plankorsningen?
	a. Tar omedelbart kontakt med tågklareraren; anmäler korsningsnamn eller omgivande driftplatser och kilometertal samt att korsningen bevakas.
	b. Vid arbete utväxlas uppgifterna i stället med A-skyddets, S-skyddets eller spärrfärdens tillsyningsman.
10. Vem utför tågklarerarens uppgifter inom D-skydd?
	a. Huvudtillsyningsmannen.
11. Vad ansvarar tågklareraren för efter vägvaktens anmälan?
	a. Dokumentera den, se till att färder orderges och fortlöpande informera vägvakten om närmast kommande tågfärder och spärrfärder.
12. Hur länge tjänstgör vägvakten om anläggningen varnar utan att rörelse närmar sig?
	a. Tills plankorsningen fungerar normalt igen.
13. När behövs vägvakt vid anläggning som inte varnar när rörelse närmar sig?
	a. Bara när tågfärd eller spärrfärd ska passera; motsvarande gäller tillfällig korsning eller tillfällig bevakning utan anläggning.
14. Vilken information ska lämnas vid byte av vägvakt?
	a. Orsaken till bevakningen och vilka åtgärder som gjorts med anläggningen.
	b. Alla fortfarande aktuella underrättelser.
15. Vad gör vägvakten när tjänstgöringen börjar?
	a. Kontrollerar att ordergivning sker, frikopplar och lyfter bommarna för hand och stänger av ljudsignaleringen.
16. Vilka åtgärder vidtas när färd närmar sig korsningen?
	a. Om möjligt fälls bommarna, ljudsignalering aktiveras och rött ljus visas mot vägen.
	b. Om normal varningssignalering inte kan användas varnar vägvakten vägtrafikanterna.
17. Vad betyder handsignalen ”klart”?
	a. Planerade varningsåtgärder är genomförda och föraren behöver inte stanna före korsningen.
18. Vad gäller om tågklareraren uppger att en färd saknar order om felaktig anläggning?
	a. Varningssignalering ska vara igång, bommar nere och vägtrafik släpps inte över förrän tåget passerat.
19. När ska tågläget kontrolleras innan stora/långsamtgående vägfordon släpps över?
	a. Infrastrukturförvaltaren ska föreskriva det för korsningar med särskilt besvärliga siktförhållanden; vägvakten kontrollerar då omedelbart innan passage.
""",
    "08m-tagfard-tillagg-system-m": """Modul 8M – Tågfärd – Tillägg för system M (giltig från 1 juni 2025)
1. Hur skiljer sig tågfärd i system M från system H?
	a. Bevakningssträckan säkras genom manuella rutiner; vissa banor saknar tågskyddssystem.
	b. Driftplatser kan ha huvudspår utan teknisk hinderfrihetskontroll eller egen mellansignal; utfartssignal kan saknas och driftplatser kan vara obevakade.
	c. Modulen innehåller tillägg och ändringar; i övrigt gäller system H:s tågfärdsregler.
2. Hur ska begreppen driftplats och linje förstås i M-reglerna?
	a. Om inte annat sägs avses bevakad driftplats; med linjen avses också obevakade driftplatser.
	b. Obevakade driftplatser ingår i bevakningssträckan och hanteras regelmässigt som linje.
3. Vilka extra uppgifter ska tågfärdens körplan innehålla?
	a. Om färden vänder på obevakad vänddriftplats och vilka driftplatser som är obevakade.
	b. Vilka bevakade/obevakade driftplatser som passeras och tiderna.
	c. Var tågklareraren ska ge handsignal ”körtillstånd”.
	d. Var och med vilka tåg kontrollmöten ska ske.
4. Hur kan körtillstånd ges i system M?
	a. På vissa bevakade driftplatser ges det genom handsignal ”körtillstånd”.
	b. På obevakad driftplats gäller reglerna för körtillstånd på linjen i 8H.
	c. Efter handsignal får tåget påbörjas som säkrad rörelse från stillastående plats.
5. Vad gäller om tåget stannar före platsen där handsignal körtillstånd ska ges och vid mellansignal i stopp?
	a. Det tidigare körtillståndet upphör; nytt körtillstånd fås genom ”kör” i signalen och gäller längst till tågfärdvägens slutpunkt.
6. Vad gäller om tåget redan fått handsignal körtillstånd och stannar vid mellansignal/utfartssignal i stopp?
	a. Körtillståndet upphör men ett nytt körtillstånd ges genom ”kör” i signalen.
7. Vilken hastighetsgräns gäller vid igångsättning efter handsignal?
	a. Säkrad rörelse får användas; utan ATC-besked högst 40 km/tim genom växlar före närmaste huvudsignal eller, om utfartssignal saknas, driftplatsgränsen.
8. Vad ska tågklareraren kontrollera innan utfartssignal ställs till kör?
	a. Bevakningssträckan är reserverad för tåget.
	b. Mötande tåg har kommit in till driftplatsen.
9. När krävs handsignal körtillstånd och vilka säkerhetskontroller görs först?
	a. När körplan eller säkerhetsorder anger det, innan start, passage av S-tavla eller lämnande av driftplats.
	b. Tågfärdvägen är reserverad, närmaste huvudsignal visar kör eller giltigt stoppassagemedgivande finns.
	c. Växlar mellan tåget och huvudsignal ligger rätt, är i kontroll och inte oavsiktligt omställbara; skyddande växlar/spårspärrar har motsvarande skyddande låsta läge.
	d. Om utfartssignal saknas kontrolleras bevakningssträckans reservation och att mötande tåg kommit in.
10. När får handsignal körtillstånd ges muntligt?
	a. Till stillastående tåg om driftplatsen har utfartssignal som gäller för tåget.
	b. Till tåg i rörelse bara om infrastrukturförvaltarens regler och linjeboken särskilt medger det; samma kontroller som för handsignal görs.
11. Hur görs förarens kontrollmöte?
	a. Körplan/säkerhetsorder anger mötande tåg och driftplats; föraren frågar tågklareraren om tåget kommit in.
	b. Tågklareraren kontrollerar och lämnar besked; föraren får själv se tåget om detta ger tillräcklig säkerhet.
	c. Tåget får inte lämna förrän kontrollen är gjord eller order anger att mötet bortfallit/flyttats.
12. Hur lämnas ankomstanmälan vid särskild linjeplats eller obevakad driftplats?
	a. Om säkerhetsorder anger sådan anmälan efter spärrfärd efter tåg lämnas den när platsen passerats; platsen får inte vara obevakad vänddriftplats för tåget.
	b. Inga fordon får lämnas kvar på huvudspår på bevakningssträckan.
13. Hur hanteras K16-nyckel och växlar på linjeplats/obevakad driftplats?
	a. Föraren hämtar K16-nyckel vid behov och lämnar den vid nästa bevakade driftplats.
	b. Växlar får manövreras när tåget har uppehåll och stannat där, om linjeboken anger det.
14. När får tågklareraren återta kör i huvudsignal och tågvägslåsning?
	a. På driftplats där handsignal ska ges, medan tåget står stilla och före handsignal körtillstånd, får kör återtas och tågvägslåsning upphävas utan föregående samtal.
15. Vilka särskilda förutsättningar kan finnas för huvudsignal utan försignalering?
	a. Föraren kan under normala siktförhållanden se signalen på tillräckligt avstånd och stanna före den om den inte visar kör.
	b. Orienteringstavla finns på försignalavstånd; regeln omfattar angivna linjeplats-/infartssignaler och vissa mellansignaler.
16. Krävs anmälan när linjeplatssignal visar stopp?
	a. Nej, föraren ska inte anmäla stoppbesked vid linjeplatssignal.
17. När får gemensamt stoppassagemedgivande ges för mellansignal och ytterplacerad utfartssignal?
	a. Om färden inte kan komma ut på annan bevakningssträcka eller annat spår än avsett.
	b. På obevakad driftplats får medgivandet, utöver motsvarande regler, omfatta flera huvudsignaler.
18. Vilka kontroller gäller för stoppassagemedgivande på bevakad driftplats?
	a. Reglerna för infarts- och mellansignal i system H gäller även utfartssignal i M.
	b. Vid ytterplacerad utfartssignal ges inte beskedet kontrollera växlarna; tågklareraren gör kontroller som krävs för kör.
19. Hur går tåget förbi huvudsignal i stopp på obevakad driftplats?
	a. Föraren stannar och anmäler till tågklareraren för gränsdriftplats; denne kontrollerar bevakningsstatus.
	b. Om driftplatsen inte ska vara bevakad kan medgivande omfatta samtliga huvudsignaler, med formuleringen ”Tåg 00 får passera samtliga signaler i zz. Kontrollera växlarna.”
	c. Krypfart används på driftplatsen och växlar kontrolleras; där föraren säkert konstaterar att växlar/spårspärrar saknas får halv siktfart användas.
	d. Restriktionen gäller till nästa huvudsignal som visar kör eller längst till driftplatsgränsen; därefter får tågskyddssystemet startas om.
20. Vad gäller vid utfartssignal med linjeplatsfunktion som visar stopp?
	a. Halv siktfart vid linjeplatsen; kontrollera växlar eller brosignal, även under gång om tydligt synliga.
	b. Efter passage får föraren stanna lämpligt och starta om tågskyddssystemet.
21. Vad gäller vid linjeplatssignal i stopp?
	a. Efter stopp får tåget passera med halv siktfart till växel/bron passerats, och växel- eller brosignal kontrolleras.
	b. Anmäl vid lämpligt tillfälle stoppbeskedet och särskilda iakttagelser till tågklareraren.
	c. Efter berörd växel/bro får tåget stanna lämpligt och tågskyddssystemet startas om.
22. Vilken gräns gäller utan ATC-besked inom ATC-område efter de beskrivna signalpassagerna?
	a. Högst 80 km/tim tills körning åter sker med ATC-besked.
23. Vad gäller vid fel på fordonets tågskyddssystem i system M?
	a. 80 km/tim-gränsen för körning utan verksamt tågskyddssystem gäller inte på område utan ATC.
24. Hur hanteras fel på broms på sista fordonet om tåget inte bromsas automatiskt vid självavkoppling?
	a. Föraren anmäler till tågklareraren för nästa bevakade driftplats; tåget anses inte helt inne förrän detta kontrollerats/bekräftats, exempelvis med slutsignal.
25. Vad innebär medgivande att fortsätta utan slutsignal?
	a. Spärrfärd, A-skydd och L-skydd får inte anordnas efter tåget.
26. Hur anges position när hjälpfordon behövs i system M?
	a. Ange mellan vilka driftplatser/linjeplatser tåget finns; om hela tåget är inom obevakad driftplats ange dess namn.
	b. Om hela tåget är mellan linjeplatsens yttersta växlar eller utmed plattform, ange linjeplatsens namn.
27. När övergår växling som inleder tågfärd till tågfärd?
	a. Omedelbart före passage av närmaste huvudsignal eller när tågklareraren ger handsignal körtillstånd.
28. Vilka regler gäller för främsta fordon utan tågskyddssystem på bana utan tågskydd?
	a. Tågfärd får framföras även om främsta fordonet saknar tågskyddssystem.
29. Vad gäller innan backning från linjen tillåts?
	a. Föraren kontaktar tågklarerare för någon av bevakningssträckans gränsdriftplatser.
	b. Ingen annan trafikverksamhet får pågå på backningssträckan.
	c. Backning från bevakad driftplats ut på bakomvarande bevakningssträcka kräver avspärrning tills hela tågsättet lämnat sträckan.
30. Vad gäller vid driftplats där tågfärdvägens slutpunkt är en S-tavla?
	a. Tågklareraren kan behöva stoppa tåget vid infartssignalen om nästa bevakningssträcka inte är reserverad och kan orderge uppehåll/underrätta förare.
31. Vad ska föraren göra om föreskriven handsignal körtillstånd inte ges?
	a. Stanna om möjligt senast vid tågfärdvägens slutpunkt och kontakta tågklareraren för driftplatsen, annars nästa bevakade driftplats.
	b. Om driftplatsen ska vara obevakad ges säkerhetsorder om ändrad bevakning; annars står tåget kvar tills handsignal ges.
32. Vad gör föraren om kontrollmötesbesked saknas och mötande tåg inte kan ses?
	a. Stannar och kontaktar tågklareraren på driftplatsen, annars nästa bevakade driftplats; tågklareraren kan orderge ändrade förutsättningar.
	b. Tåget lämnar inte förrän möteskontroll skett eller order om ändrade förutsättningar mottagits.
33. Hur trafikeras obevakad vänddriftplats?
	a. Den ska anges i körplanen; föraren lämnar ankomstanmälan till angiven tågklarerare även när tågsättet står på huvudspår där.
	b. Innan avgång krävs muntligt körtillstånd från tågklareraren för närmaste bevakade driftplats.
	c. Särskilda 8HM-kontroller av växlar/spårspärrar/signaler vid muntligt körtillstånd gäller inte.
""",
    "09m-sparrfard-tillagg-system-m": """Modul 9M – Spärrfärd – Tillägg för system M (giltig från 1 juni 2025)
1. Vad skiljer spärrfärd i system M från system H?
	a. Bevakningssträckan avspärras med manuella rutiner.
	b. Huvudspår kan sakna teknisk hinderfrihetskontroll och huvudsignaler; utfartssignal kan saknas och driftplatser kan vara obevakade.
	c. Obevakade driftplatser ingår i bevakningssträckan och hanteras som linje om inget annat anges.
	d. Modulen kompletterar 9HMS; i övrigt gäller system H-regler.
2. Vad ska körplanen ange om gränsdriftplatsen är obevakad?
	a. Att den är obevakad; en obevakad gränsdriftplats ingår i spärrfärdssträckan.
3. Vem hämtar K16-nyckeln, och när får den användas?
	a. Tillsyningsmannen hämtar den och får använda den först efter starttillstånd.
4. När ska K16-nyckeln återlämnas och vad om den ännu inte återlämnats vid avslut?
	a. Snarast och senast ett dygn efter att den inte längre behövs, om inte infrastrukturförvaltarens regler medger senare återlämning.
	b. Avslutsanmälan ska upplysa att kvarvarande nyckel inte används: ”K16 är i förvar.”
5. Vad krävs innan tågklareraren ger starttillstånd i system M?
	a. Tågklareraren avspärrar bevakningssträckan.
	b. Frihetskontrollen gäller inte vid spärrfärd efter tåg; kortslutningskravet vid uppförande från sidan gäller inte.
6. När krävs samråd på obevakad driftplats?
	a. När spärrfärdssträckan och annan spärrfärdssträcka har den obevakade driftplatsen som gemensam gränspunkt.
7. Vilka hastighets- och växelregler anges för obevakad driftplats?
	a. Halv siktfart gäller på obevakad driftplats som är gemensam gränspunkt med annan spärrfärd.
	b. Växlar får manövreras när spärrfärdssättet finns där om linjeboken anger det.
8. Vad ska göras vid avslutsanmälan om K16-nyckel inte återlämnats?
	a. Anmäl att nyckeln inte används och är i förvar; återlämna den snarast och senast inom ett dygn efter att behovet upphört (om inte särskilt undantag gäller).
9. Vad gäller vid direktplanering?
	a. Tågklareraren samråder med tågklareraren för bevakningssträckans gränsdriftplats innan körplanen godkänns.
10. Behöver stopp vid linjeplatssignal i stopp anmälas?
	a. Nej. Tillsyningsmannen gör ingen anmälan om stoppbesked från linjeplatssignal.
11. När får flera huvudsignaler på obevakad driftplats omfattas av ett stoppassagemedgivande?
	a. Om driftplatsen inte ska vara bevakad för spärrfärden; tågklareraren kontrollerar status och anger att alla signaler på platsen får passeras.
12. Hur framförs spärrfärd genom obevakad driftplats efter sådant medgivande?
	a. Krypfart, kontroll av att växlar i färdvägen sluter i rätt läge.
	b. Där det säkert konstateras att växlar och spårspärrar saknas får halv siktfart användas.
	c. Hastighetsvillkoren gäller fram till nästa huvudsignal i kör eller längst till driftplatsgräns; därefter får tågskyddssystemet startas om.
13. Vad gäller vid utfartssignal med linjeplatsfunktion som visar stopp?
	a. Halv siktfart vid linjeplatsen och tillsyningsmannen kontrollerar växellägen/brosignal.
	b. Kontrollen får göras under gång om anordningen tydligt kan ses.
14. Vad gäller vid linjeplatssignal som visar stopp?
	a. Efter stopp får signalen passeras med halv siktfart till dess växel eller bro passerats; växellägen/brosignal kontrolleras.
	b. Föraren får därefter stanna lämpligt och starta om tågskyddssystemet.
	c. Tillsyningsmannen anmäler vid lämpligt tillfälle stoppbesked och särskilda iakttagelser.
15. Hur hanteras signal som visar stopp på bevakad driftplats?
	a. Regler för infarts- och mellansignaler i H gäller även utfartssignaler i M.
	b. För medgivande för ytterplacerad utfartssignal ges inte beskedet kontrollera växlarna; erforderliga kontroller för kör görs.
16. Vad gäller om spärrfärden går i stoppassagemedgivande över flera huvudsignaler?
	a. På obevakad driftplats får medgivandet, utöver vad som gäller bevakad driftplats, omfatta flera signaler.
	b. På bevakad driftplats får mellansignal och efterföljande ytterplacerad utfartssignal omfattas om färden inte kan ledas ut på annan sträcka/spår än avsett.
17. Vilka dokumenterade extra förutsättningar gäller spärrfärd efter tåg i system M?
	a. Linjeboken förbjuder inte förfarandet; aktuellt tåg har inte pålok; ”efter tåg” anges i körplan.
	b. Start på linjen eller obevakad driftplats kräver att tillsyningsmannen ser tåget med slutsignal passera startplatsen.
18. Vilka ytterligare villkor gäller när spärrfärd efter tåg följer resandetåg?
	a. Sträckan omfattar endast del av bevakningssträckan.
	b. Resandetågets förare har ankomstanmälan vid spärrfärdssträckans bortre gräns angiven i körplan/säkerhetsorder.
	c. Trafikledningen får tillämpa ankomstanmälansrutinen även på andra tåg.
19. Vilka regler gäller för hjälpfordon i relation till spärrfärd efter tåg?
	a. Hjälpfordon ordnas inte som spärrfärd efter tåg utan enligt särskilda hjälpfordonsregler.
20. Vad verifieras vid avstämning och starttillstånd för spärrfärd efter tåg?
	a. Tillsyningsmannen anger att spärrfärden går efter visst tåg; tågklareraren kontrollerar tågnumret och eventuell ankomstanmälan.
	b. Om start på linje/obevakad driftplats sker återkommer tillsyningsmannen efter att ha sett tåget passera, om detta inte redan skett.
	c. Vid starttillstånd bekräftar tillsyningsmannen tågets passage med slutsignal och tågklareraren bekräftar eventuell ankomstanmälan.
	d. Formulering: ”Spärrfärd xx efter tåg 00 får starta.”
21. Vilken hastighet gäller när spärrfärd efter tåg går i samma riktning?
	a. Högst hel siktfart.
	b. Begränsningen gäller inte där tillsyningsmannen själv sett tåget lämna sträckan, och gäller vid bortre gränsplats bara om tågklareraren inte bekräftat ankomstanmälan.
22. När får resande medfölja i spärrfärd efter tåg?
	a. Inte alls.
23. Vad ingår i spärrfärdssträckan när en obevakad driftplats utgör gränspunkt?
	a. Själva obevakade driftplatsen ingår i sträckan.
24. Vilket ansvar gäller i övrigt för spärrfärd i M?
	a. Tilläggen i 9M ändrar endast angivna M-förhållanden; övriga 9HMS-regler gäller.
""",
    "08e-tagfard-system-e2-e3": """Modul 8E – Tågfärd – System E2 och E3 (giltig från 1 juni 2025)
1. Vad kännetecknar tågfärd och varför säkras färdvägen?
	a. Storfordon går normalt i bestämd riktning från driftplats/driftplatsdel till annan.
	b. Tåget framförs normalt som säkrad rörelse; färdvägen säkras mot konfliktande färder och verksamheter.
	c. Körtillstånd krävs före start och när föregående tillstånd upphört.
2. Vilka uppgifter ska körplanen innehålla?
	a. Unik beteckning, start-/slutplats och tider samt driftplatser/driftplatsdelar som passeras.
	b. Uppehåll, tider och trafikutbyte samt om färden är resandetåg.
	c. Specialtransportens högsta hastighet och punktnedsättning för bro, tunnel eller liknande.
3. Vem ansvarar för bemanning och trafiksäkerhet?
	a. Järnvägsföretaget utser förare som ansvarar för trafiksäkerheten.
	b. Vid resandetåg utses ombordansvarig med övergripande ansvar för resande; företagsregler anger krav och arbetsfördelning.
	c. Förare ska ha geografisk kännedom och vara i främsta förarhytten; andra kräver företagets medgivande.
4. När ska extra person medfölja vid punktnedsättning?
	a. Om järnvägsföretaget bedömer att föraren inte lätt kan hitta platsen eller inte säkert kan följa många punktnedsättningar.
5. Vilka kontroller av drivfordon och kommunikation görs före start?
	a. Drivfordonet är tillåtet på sträckan och radiokontakt med radioblockcentralen är etablerad.
	b. Tågskyddssystemet är verksamt på främsta fordonet med rätt värden och om möjligt tillslaget på övriga fordon.
	c. Säkerhetsgrepp fungerar; broms kan manövreras och fungerar; frontsignal finns.
6. Vad ansvarar järnvägsföretaget respektive tågsättsklargöraren för?
	a. Företaget ansvarar för löpdugliga fordon och utser tågsättsklargörare.
	b. Klargöraren kontrollerar sammansättning, kopplingar, fordon och last, slutsignal, tågsättsuppgifter; bromsprov följer modul 11.
	c. Vid start ska broms finnas på minst två axlar på första och sista fordonet och automatiskt sättas till vid oavsiktlig delning.
7. Vilka begränsningar styr fordonssättets sammansättning och specialtransport?
	a. Linjebokens banbegränsningar gäller.
	b. Infrastrukturförvaltarens tillstånd krävs för överskriden lastprofil, tillåten axellast eller hastighetsgräns med hänsyn till axellast.
8. Hur beräknas tågsättets största tillåtna hastighet?
	a. Det lägsta av drivfordonets/sträckans gräns, långsammaste fordonet, bromsförmåga, axellast, förarutbildning, säkerhetsorder och specialtransport.
9. När matas största tillåtna hastighet in i tågskyddssystemet?
	a. Före tågfärd och när förutsättningar ändras; undantag är punktnedsättning till följd av specialtransport.
10. Vilka uppgifter och dokument ska föraren ha tillgängliga?
	a. Längd, vikt, bromsvikt/procent, axellast för vagnar över 20 ton samt hastighet för långsammaste fordonet.
	b. Giltiga säkerhetsorder, så aktuell tågorder som möjligt, körplan, blanketter, linjebok och rätt klocka.
	c. Säkerhetsorder/tågorder/körplan ska finnas framme; mottagningsblanketter arkiveras enligt företagsregler.
11. När får tågfärd påbörjas och återupptas efter stopp?
	a. När tåget positionerats och fått körtillstånd, normalt tekniskt körbesked.
	b. Vid stopp får det återstarta om körtillståndet gäller och inte återkallats med order om att stå stilla.
12. Hur får tågklareraren återkalla körtillstånd?
	a. I första hand återta tekniskt körbesked; nödsituation kan kräva nödstoppskommando.
	b. Annars ges skriftlig order ”stå stilla”, som även kan återkalla tidigare skriftligt tillstånd.
13. Vad gäller efter order om att stå stilla?
	a. Tåget får inte fortsätta förrän ordern upphävts skriftligt och nytt körtillstånd finns.
	b. Förare repeterar/dokumenterar och håller tåget stilla; tågklareraren bekräftar rätt uppfattning.
14. Hur avslutas trafikutbyte på resandetåg?
	a. Med avgångssignalerare: förare ger klart för avgång efter körtillstånd, signaleraren kontrollerar tid och avslutat trafikutbyte och ger avgång.
	b. Om stopp ges strax efter avgång upprepas proceduren; utan avgångssignalerare inväntar föraren avslutat trafikutbyte.
15. Vilken hastighet gäller vid start och vid vägskydd strax efter start?
	a. Hastighet enligt tågskyddssystemet; vid ”ingång till full övervakning” högst hastigheten före punkten där säkrad rörelse börjar tills hela tåget nått området.
	b. Om vägskydd inte varnar innan start körs så sakta att anläggningen hinner varna innan tåget når den.
16. Hur fastställs tågfärdens hastighet under gång?
	a. Den lägsta av tågsättets STH, tågskyddsbesked, hastighetstavla, driftlägesregler, startregler och särfallsbegränsningar.
	b. Vid tekniskt körbesked över 40 km/tim och besvärlig sikt behöver föraren inte ta hänsyn till att signaler/tavlor inte syns på tillräckligt avstånd.
17. Hur prioriteras stopplats vid resandeuppehåll respektive annat uppehåll?
	a. Resande: säkerhetsorder, körplan, uppehållstavla, lämplig plattformspunkt, färdvägens slutpunkt.
	b. Annat: säkerhetsorder, körplan, stopplatstavla, lämplig signalpunkt, färdvägens slutpunkt, lämplig punkt på linjens trafikplats.
	c. Ändrad stopplats orderges av tågklareraren; onödigt uppehåll får hoppas över endast om körtillstånd förbi finns och företagsregler medger.
18. När och hur uppdateras tågdata?
	a. Nytt tågnummer matas in före avgång från driftplats; andra ändrade tågdata uppdateras innan färden fortsätter.
19. När ska ankomstanmälan lämnas?
	a. När säkerhetsorder, körplan eller tågklarerare kräver det; tåget ska vara helt innanför driftplatsgränsen.
	b. Inga fordon får vara kvar på huvudspår på bevakningssträckan.
20. Vad krävs vid passage in till E2 från annat trafikeringssystem?
	a. Radiokontakt senast vid radiosignaleringstavla; körtillstånd krävs för systemgränspunkt.
	b. Om radiokontakt/tekniskt besked saknas krävs skriftligt körtillstånd; befintligt tillstånd gäller fram till gränsen.
	c. E3 tillämpar motsvarande passagevillkor.
21. Vad överlämnas vid förarbyte?
	a. Frånträdande förare lämnar över gällande säkerhetsorder; tillträdande kvitterar dem.
22. Hur agerar föraren vid stoppbesked?
	a. Stanna omedelbart vid rangersignal, blinkande frontljus, rörlig stoppsignal eller förlorat tekniskt besked; undersök förhållandena.
	b. Vid annat stoppbesked får tåget fortsätta fram till signalen; oväntat stopp under säkrad rörelse stannas före om möjligt, annars snarast.
	c. Vid siktrörelse kunna stanna före; om besked ändras för sent stanna snarast efter och tillämpa stoppreglerna.
23. När ska stoppbesked anmälas?
	a. Efter stopp vid signal i stopp eller tekniskt körbesked saknas; om orsaken är uppenbar får föraren avvakta.
24. Vad krävs vid avsaknad av tekniskt körbesked?
	a. Skriftligt körtillstånd; tågklareraren ska först uppfylla reglerna i modul 17E.
	b. Föraren känner till nästa signalpunktstavla och kontrollerar linjeboken vid behov.
25. Hur hanteras okänd position vid signalpunktstavla?
	a. Om positionen ensam orsakar avsaknad av besked och tåget står vid signalpunktstavla kan blankett 07 medge start i ”särskilt ansvar” mot tavlan.
	b. Tågklareraren kontrollerar rimlighet, matar in position, reserverar normal tågväg och ger vid behov stoppassagemedgivande.
	c. Förare kvitterar särskilt ansvar och kör halv siktfart tills tekniskt körbesked; tavla passeras endast med medgivande.
26. Vad gäller efter driftläge ”nödstopp”?
	a. Föraren får inte trycka start utan skriftligt tillstånd blankett 02; tågklareraren kontrollerar hinder, reserverar väg fram till närmaste signalpunkt och lämnar växelbesked.
	b. Växlar kontrolleras enligt besked; krypfart genom växlar/spårspärrar och halv siktfart på säkert växelfritt spår; hastighetsvillkor gäller till tekniskt besked.
	c. Blankett 02 kan också innehålla ”får inte flyttas” så att förarplats kan avaktiveras.
27. Vad gäller efter återkallat tillstånd och order om att stå stilla?
	a. Fortsättning kräver blankett 04 som häver ordern; om tekniskt besked saknas krävs även skriftligt tillstånd enligt reglerna för sådana fall.
28. Hur fungerar skriftligt körtillstånd i andra situationer?
	a. Blankett 01 kan ge stoppassagemedgivande för en signalpunktstavla åt gången och vid behov bara körtillstånd fram till tavlan.
	b. Tågklareraren anger ”växlarna ligger rätt” bara om de är i kontroll och inte oavsiktligt kan ändras; annars ”kontrollera växlarna”.
	c. På driftplats kan medgivande kombineras för flera växlingsdvärgsignaler; hinder i färdväg/skyddssträcka orderges.
29. Vilka hastigheter och kontroller gäller vid körning på skriftligt tillstånd?
	a. Med besked ”växlarna ligger rätt”: hel siktfart; ”kontrollera växlarna”: halv siktfart på säkert växelfritt avsnitt och krypfart genom växlar/spårspärrar.
	b. Motväxel kontrolleras från marken innan fordon förs in; medväxel kontrolleras enligt företagsregler.
	c. Dvärgsignal ”lodrätt”/”snett vänster” ersätter växelkontroll på dvärgsignalsträckan; hastighet hel/halv siktfart därefter.
30. Vad gäller vid växlingsdvärgsignal i stopp och skredvarningsstopplykta?
	a. Dvärgsignal i stopp kräver stopp och kontakt; medgivande kan ges enligt reglerna för skriftligt tillstånd.
	b. Skredvarningsstopplykta får passeras först efter tågklarerarens medgivande, vilket förutsätter infrastrukturförvaltarens tillstånd; blankett 21 används.
31. Hur agerar tåget när vägskydd signalerar stopp före plankorsning i E2?
	a. Bromsa genast och ge ”tåg kommer” upprepade gånger vid hyttstopp eller oorderad 20 km/tim-nedsättning, om stopp säkert kan undvikas.
	b. Utan tekniskt besked: stanna före V-signal i stopp eller vägskyddstavla; fortsätt efter kontroll att det är riskfritt och signalera fram till korsningen.
	c. Fel anmäls snarast till tågklareraren; med order om fel stanna före korsning och fortsätt efter kontroll; med vägvakt får fortsätta när denne varnat. Högst 40 km/tim över korsningen.
32. Vad gäller vid plattformsövergång som inte varnar?
	a. Får passeras om vakt bevakar, eller om föraren kan se att ingen kan komma i vägen; signalera ”tåg kommer” vid behov.
33. Vad görs efter obehörig passage av signalpunkt eller stoppvisande signal?
	a. Stanna omedelbart och underrätta tågklareraren med signalens beteckning eller så noggrann beskrivning som möjligt.
	b. Fortsättning kräver skriftligt körtillstånd och stoppassagemedgivande; nödstopp hanteras enligt nödstoppreglerna.
	c. Växlingsdvärgsignal/skredvarningsstopplykta i stopp kräver särskilt medgivande enligt respektive regel.
34. Hur hanteras fel på tågskyddssystem eller radiokommunikation?
	a. Om fordonet inte kan ta emot tekniskt körbesked, kontakta tågklareraren och följ skriftligt tillstånd; på linjen körs normalt till närmaste driftplats för felavhjälpning/fordonsbyte.
	b. Vid bruten radio stanna; fortsätt först efter återställd radio och tekniskt besked eller skriftligt tillstånd efter konstaterat att radio inte kan upprättas.
	c. Balisläsningsfel med bromsning kräver skriftligt förfarande om nytt besked saknas; nytt besked medger fortsatt färd utan restriktion.
35. Vilka hastighets-/åtgärdsregler gäller vid fordonsfel?
	a. Bromsfel första/sista fordon: högst 40 km/tim till lämplig driftplats; felaktig broms i resandefordon kräver bemannad handbroms.
	b. Hårda hjulslag: tåg stoppas före driftplats och orderges högst 10 km/tim in; hjul undersöks där.
	c. Felaktigt säkerhetsgrepp: 40 km/tim, om inte person kan avbryta pådrag och stoppa.
	d. Fel på tyfon/vissla: högst hel siktfart; högst 10 km/tim vid ljudsignaltavla.
36. Vad gäller vid saknad frontsignal eller slutsignal?
	a. Frontsignalfel anmäls; vid god sikt fortsätt till driftplats, men i mörker/dålig sikt stanna, om inte föraren/tågklareraren bedömer att färd till lämplig driftplats behövs, då högst 40 km/tim.
	b. Vid frontsignalfel ges ”tåg kommer” före kända plankorsningar utan vägskydd/gångväg och regelbundet för att varna personal.
	c. Saknad slutsignal anmäls och tåget stoppas på lämplig driftplats; fortsättning utan signal kräver säkerhetsorder och medför förbud mot spärrfärd, A-skydd och L-skydd efter tåget.
37. När får tåget manövreras från bakre hytt?
	a. Om fel inträffat efter start; skriftligt körtillstånd krävs.
	b. Med signalgivare främst krävs talförbindelse, uppsikt, växlingssignaler och stoppmöjlighet; högst hel siktfart.
	c. Med biträdesförare i bakre hytt kan högst 80 km/tim gälla om främre tågskydd/full övervakning, säkerhetsgrepp, bromsmanöver och talförbindelse fungerar; annars 40 km/tim.
38. Hur begärs och genomförs hjälpfordon?
	a. Föraren begär på blankett 22; tågklareraren återkallar körtillstånd innan hjälpfordon ordnas.
	b. På driftplats framförs hjälp som växling; på linjen som spärrfärd med hjälpfordon.
	c. Efter hjälp följer överenskommen sammankoppling/undantransport och nytt körtillstånd eller fortsatt spärrfärd; inga fordon lämnas kvar på bevakningssträckan.
39. Vad krävs om fordon måste lämnas kvar på linjen?
	a. Säkra mot rullning; annars begär hjälpfordon. Fortsättande del får ingen slutsignal och kräver ny bromsberäkning/tågdata samt bromskontroll på sista vagnen.
	b. Anmäl före fortsatt färd; tågklareraren avspärrar sträckan och kvarvarande fordon hämtas med hjälpfordon.
40. När får tågsätt inleda tågfärd som växling eller övergå till växling?
	a. Högst 30 km/tim så länge någon del är på sidospår.
	b. Vid särskilt angivna driftplatser kan växling övergå direkt till tågfärd efter körtillstånd och före signalpunktstavla; tågskyddssystemet är verksamt.
	c. Övergång från tågfärd till växling sker enligt linjebokens villkor och plats; därefter gäller växlingsregler.
41. När får tågfärd ledas om via annan driftplatsdel?
	a. Först när tågklareraren verifierat specialtransportvillkor, säkerhetsorder och att tågsättet får framföras enligt företagets regler.
	b. Order om omledning ges som säkerhetsorder; berörda tågklarerare kommer överens och driftplatsdel utan körplansuppgift är genomfart om inte uppehåll orderges.
42. Vad är backning vid tågfärd och när får den användas?
	a. Tillfällig rörelse motsatt körplanens riktning efter gemensam bedömning förare/tågklarerare att det behövs vid avvikelse.
	b. Endast på huvudspår och inom körplanens område; tågklareraren fastställer/dokumenterar sträckan.
	c. Tre former: föraruppsikt, signalgivaruppsikt, eller utan uppsikt endast om inget av de två första alternativen är möjligt.
43. Vilka hastigheter och säkringsvillkor gäller vid olika former av backning?
	a. Föraruppsikt högst 40 km/tim, normalt tekniskt besked; signalgivaruppsikt högst hel siktfart med talförbindelse och fri/säkrad sträcka.
	b. Utan uppsikt högst 10 km/tim; normalt högst 200 m på linjen och 200 m skyddssträcka, enligt fastställd variant.
	c. Tågklareraren säkrar backningssträcka; utan uppsikt även skyddssträcka och vägskydd; order ges på blankett 22.
44. Vilka särskilda regler gäller för backning utan uppsikt i E3?
	a. Driftläge nödbackning används; backningstågväg låses hela sträckan och skyddssträcka behövs inte.
	b. Backning utan uppsikt får inte medges över plankorsning med vägskyddsanläggning.
45. När får ett resandetåg backa kort utan tillstånd vid plattform?
	a. Om det oavsiktligt gått högst 10 m för långt, backning omedelbart påbörjas och ingen övergång eller signalpunkt/dvärgsignal passeras; tåg utan behörig passage.
46. Hur avslutas backning och vad gäller för passage av signalpunkt under backning med signalgivare?
	a. Föraren anmäler avslutad backning när tåget står stilla och inte är i förbikopplat läge; återuppta färd först med körtillstånd vid behov.
	b. Stanna vid signalpunktstavla; passera först efter muntligt stoppassagemedgivande; dvärgsignal i stopp hanteras motsvarande.
""",
    "09e-sparrfard-system-e2-e3": """Modul 9E – Spärrfärd – System E2 och E3 (giltig från 1 juni 2025)
1. Vad är spärrfärd och hur rör den sig?
	a. Trafikverksamhet som tillåter spårfordon, stor- eller småfordon, i valfri riktning på upplåten sträcka.
	b. Den används för arbetsrelaterad transport, linjetransport till/från driftplats och resor som börjar/slutar på linjen; visst arbete kan ingå.
2. Hur hindras tågfärd från att komma in på spärrfärdssträckan?
	a. Tågklareraren avspärrar bevakningssträckan; enbart småfordon kan kräva särskilda åtgärder då spårledning inte säkert kortsluts.
3. Hur planeras spärrfärd och hur omfattande får sträckan vara?
	a. Järnvägsföretaget gör körplan i förväg som trafikledningen godkänner; vid akut behov kan direktplanering användas.
	b. Spärrfärdssträckan får omfatta högst en bevakningssträcka, inklusive rörelser på driftplats till/från sträckan.
4. Vilka driftsätt används på spärrfärdssträckan?
	a. Tekniskt körbesked eller driftläge ”skiftning”.
	b. Med tekniskt körbesked måste spärrfärden följa aktuell tågvägs riktning och går inte i valfri riktning.
5. När får resande medfölja och när får fordon sakna tågskydd?
	a. Normalt inte; undantag kräver infrastrukturförvaltarens medgivande och 5.18-villkor.
	b. Fordon utan tågskydd kan framföras endast med infrastrukturförvaltarens medgivande enligt 5.20.
6. Vilka uppgifter måste körplanen ange?
	a. Bevakningssträcka/spår, gränspunkter, start- och slutplats samt tider.
	b. Om småfordon ingår/om bara småfordon används, om tillsyningsman även är förare samt om resande medföljer.
	c. Trafikledningen tilldelar unik beteckning; samtliga uppgifter godkänns i förväg.
7. Hur beräknas minsta planeringstid?
	a. Minst en minut per kilometer vid säkrad rörelse och två minuter per kilometer vid siktrörelse.
8. När behövs inte A-skydd för arbete i samband med spärrfärd?
	a. När arbete bedrivs intill spärrfärdssättet på samma spår och tillsyningsmannen kan överblicka arbetsområdet.
	b. Körplanen ska ange vägskyddsåtgärder, föreskrivna besiktningar och andra trafiksäkerhetsåtgärder.
9. Vilket ansvar har tillsyningsman och förare?
	a. Järnvägsföretaget utser tillsyningsman för trafiksäkerhet och kommunikation med tågklarerare/andra tillsyningsmän.
	b. Tillsyningsman ska känna sträckans spåranläggningar och säkerställa körplanen; förare framför fordonen.
	c. Föraren får vara tillsyningsman om hen har uppsikt i rörelseriktningen; hytten är för personal om inte företaget medger annat.
10. Vilka fordonskrav och kontroller gäller?
	a. Tillsyningsman ansvarar för löpduglighet, sammansättning, broms och föreskrivna ljud-/ljussignaler.
	b. Föraren kontrollerar drivfordonets tillåtlighet, radiokontakt, tågskyddssystemets rätta inställning och broms.
	c. Före start kontrolleras kopplingar, fordon/last, slutsignal vid nattsignaler och upprättade uppgifter; bromsprov enligt modul 11.
11. När krävs specialtransporttillstånd och vilka dokument ska tillsyningsmannen ha?
	a. Tillstånd krävs vid överskriden lastprofil, axellast eller hastighetsgräns grundad på axellast.
	b. Aktuella fordonsdata (längd, vikt, broms, axellast över 20 ton, långsammaste fordons hastighet), giltiga order, körplan, blanketter, linjebok och rätt klocka.
	c. Dokument hålls tillgängliga och ifyllda orderblanketter arkiveras enligt företagsregler; uppgifter meddelas föraren.
12. Hur fastställs spärrfärdssättets största tillåtna hastighet?
	a. Lägsta av 70 km/tim, drivfordon/linjebok, långsammaste fordon, bromsförmåga, axellast och säkerhetsorder.
	b. Föraren matar in värdet före start och när förutsättningar ändras vid verksamt tågskyddssystem.
13. Vad ska stämmas av innan spärrfärden anordnas?
	a. Tillsyningsman och tågklarerare jämför att körplanerna stämmer.
14. Vilka trafikverksamheter kräver samråd eller hindrar start?
	a. Tåg på sträckan hindrar start på linjen; tekniskt körbesked med start från driftplats kan tillåtas när tåget färdas bort och lämnat första blocksträckan.
	b. A-, L-, E-skydd eller annan spärrfärd på sträckan kräver samråd; även skydd på spår för avslut kräver samråd.
	c. Alla samråd dokumenteras; de täcker tider/platser/arbeten/fordon, elöverbryggning, farbarhet, vägskydd och övriga risker.
15. Hur sker avstämning av spärrfärdens körplan?
	a. Tillsyningsman kontaktar tågklareraren strax före planerad start med identitet och alla planuppgifter, inklusive färdsätt och småfordon/resande där aktuellt.
	b. Tågklareraren jämför uppgifterna och kontrollerar om sträckan kan upplåtas.
	c. Gränspunkter får inte ändras; andra trafikledningsgodkända uppgifter får ändras efter överenskommelse.
16. Vilka villkor gäller för spärrfärdssträckans gränspunkter?
	a. De ska vara entydiga; i E2/E3 endast intilliggande driftplatsers infartstavlor och körplan anger berört spår.
	b. Uppförande av fordon från sidan kräver samråd om en tydligt identifierbar punkt.
17. Vad kontrollerar tågklareraren före starttillstånd?
	a. Samråd och aktuella säkerhetsorder, fri sträcka vid start på linjen/utan tekniskt besked.
	b. Med tekniskt besked från driftplats: första blocksträckan fri och inget tåg på väg mot driftplatsen.
	c. Vid fordon uppförda från sidan avspärrar och begär kortslutning i system E2.
18. Vad gör tillsyningsmannen och tågklareraren vid starttillstånd?
	a. Tågklareraren reserverar om möjligt tågväg för tekniskt besked, annars gäller skriftligt tillstånd; lämnar och dokumenterar starttillstånd.
	b. Tillsyningsmannen repeterar, genomför samrådsåtgärder, informerar förare och kontrollerar körläge; skiftning/uteblivet besked kräver skriftligt tillstånd innan tavla passeras.
	c. Enbart småfordon eller färd utan tekniskt besked anmäler passage av utfartstavla omedelbart.
19. Vilka systemskillnader gäller vid start i E3?
	a. Fordon från sidan: tågklareraren avspärrar och tillsyningsmannen externmarkerar personligen; bara denne får ta bort sin markering.
	b. Vid ”skiftning” lokalreserveras sträckan i stället för tågväg; E3 har särskild regel om okänd position.
	c. Körplan/avstämning behöver inte ange om småfordon medförs.
20. Hur får starttillstånd villkoras och vad om skiftning inte kan väljas?
	a. Villkorat tillstånd kan lyda att start får ske när tågskyddssystemet ger tekniskt körbesked.
	b. Om ”skiftning” inte kan väljas kan föraren efter starttillstånd och skriftligt tillstånd för närmaste tavla köra i ”särskilt ansvar” längst till nästa tavla.
21. Vilka hastighetsbegränsningar påverkar spärrfärden?
	a. Lägsta av spärrfärdssättets STH, tågskydd/hastighetstavla/driftläge, 40 km/tim utan tekniskt besked.
	b. Halv siktfart på gemensam spärrfärdssträcka (även gemensam linjeplats); hel siktfart på A-/L-skydd.
	c. Högst 40 km/tim vid säkerhetsgrepp/förarövervakning saknas eller automatbroms första/sista fordon inte fungerar; ytterligare 40/20 km/tim vid bristande uppsikt.
	d. Högst 30 km/tim när någon del är på sidospår; hastighetsnedsättning och övriga restriktioner gäller också.
22. När får hastigheten överstiga 40 km/tim med hänsyn till uppsikt?
	a. Föraren på främsta fordonet med fri sikt; eller i främre hytt fri sikt längs ena sidan och signalkunnig person längs den andra.
	b. Vid otillräcklig föraruppsikt får tillsyningsmannen hålla uppsikt från främsta/näst främsta fordon med signal-/bromsapparat, talförbindelse eller överenskomna handsignaler; högst 40 km/tim.
	c. Om tillsyningsmannen inte kan vara främst/näst främst och parterna bedömer uppsikten godtagbar begränsas till 20 km/tim.
23. Vad gäller på driftplats när spärrfärden kör utan tekniskt besked?
	a. Tillsyningsmannen kontrollerar växellägen och hinder som vid växling; färdriktning får inte ändras utan tågklarerarens medgivande.
	b. Plattformsövergång ska om möjligt vara avspärrad/bevakad; annars stanna före och kontrollera att rörelsen är riskfri.
24. Vilka extra skydd gäller för småfordon?
	a. Tågklareraren stänger av automatisk vägvalsläggning och magasinerade vägar; reserverar sträckan (normal tågväg helst upplåsningsspärrad) eller avspärrar.
	b. Enbart småfordon som stannar på driftplats kortsluter spårledning; kortslutning tas bort strax före fortsatt färd.
	c. Efter att spärrfärdssättet förts in på driftplats får det inte återgå till spärrfärdssträckan utan tågklarerarens medgivande.
25. Vilka villkor gäller för passage av plankorsning?
	a. Utan tekniskt besked ska spärrfärdssättet kunna stanna före vägskyddskorsning om V-signal inte visar ”passera” eller vägskyddstavla finns.
	b. Högst 40 km/tim passerar korsningen med enbart småfordon.
26. Vad gäller vid ändring av tågdata och tillsyningsman?
	a. Ändrade tågdata matas in före fortsatt färd.
	b. Avlösning överför körplan, aktuella samråd och order; båda antecknar tid, ny tillsyningsman dokumenterar/kvitterar och underrättar tågklareraren.
27. Hur får spärrfärdssätt delas och ställas upp?
	a. Avställda fordon på huvudspår säkras mot rullning; vägskydd ska inte blockera vägtrafik längre än nödvändigt.
	b. Högst fyra grupper; hela sättet sammankopplat vid in-/utfart från driftplats; grupper högst 500 m från varandra och högst halv siktfart, med förare och vid behov signalgivare i varje.
28. Vad gäller vid passage från annat system till E2/E3?
	a. Med verksamt system: radio upprättad senast vid radiosignaleringstavla och tekniskt besked krävs för gränspunkt; annars skriftligt tillstånd enligt reglerna.
29. Vad måste uppfyllas före avslut?
	a. Arbetsplats lämnas farbar; avvikelser från linjebok rapporteras; brister kräver kontakt med infrastrukturförvaltaren och hindrar avslut.
	b. Vid avslut på driftplats eller linje tas alla fordon bort från bevakningssträckans huvudspår; på linjen ställs hinderfritt och säkras mot rullning.
	c. Ny spärrfärd kan ta vid utan att fordon flyttas om starttillstånd för den nya finns före den gamlas avslut.
30. Vad ska avslutsanmälan bekräfta?
	a. Besiktningar klara, hinder/farliga föremål borta och vägskydd återställt; tillsyningsmannen meddelar beteckning och avslutstid.
	b. Tågklareraren repeterar, återtar reservation, häver avspärrning endast om ingen annan verksamhet pågår och dokumenterar tiden.
31. Vilken extra åtgärd krävs efter avslutad spärrfärd med enbart småfordon?
	a. Om det står kvar på huvudspår på driftplats kortsluts spårledningen omedelbart; bryt först precis före bortförande/ny spärrfärd.
	b. I E3 gäller detta bara driftplatser som enligt linjeboken har hinderfrihetsspårledningar.
32. När får spärrfärd direktplaneras?
	a. Vid kort varsel som omöjliggör förplanering; inte vid tillfälliga researrangemang.
	b. Tillsyningsman upprättar körplan och med tågklareraren bestäms vilka godkännandeuppgifter som gäller; unik beteckning tilldelas; sedan gäller samråd och starttillstånd.
33. Hur stoppas spärrfärd och när får tågvägslåsning upphävas?
	a. Tågklareraren återtar tekniskt besked först; nödstopp vid nödsituation; annars skriftlig order ”stå stilla”.
	b. Fortsättning kräver skriftlig order som upphäver stillaståendeorder; tågvägslåsning upphävs först efter stopp/återtaget besked.
34. Hur agerar spärrfärd vid stoppbesked?
	a. Stanna genast vid A-signal, rangersignal, blinkande frontljus, rörlig stoppsignal eller bortfall av tekniskt besked; undersök.
	b. Vid oväntat stopp under säkrad rörelse stanna före om möjligt, annars snarast; vid siktrörelse kunna stanna före signal.
	c. Efter stopp anmäler tillsyningsmannen till tågklareraren, utom när orsaken är uppenbar.
35. Vad gäller när tekniskt körbesked saknas?
	a. Spärrfärden behöver skriftligt tillstånd; tillsyningsman känner till nästa signalpunktstavla; växelbesked ges om relevant.
	b. Okänd position vid tavla: blankett 07 efter starttillstånd; position rimlighetskontrolleras, tågväg reserveras och driftläge särskilt ansvar används med halv siktfart.
	c. Efter nödstopp krävs blankett 02; växlar kontrolleras enligt besked och hastighet begränsas tills tekniskt besked återfås.
	d. I andra fall ger blankett 01 tillstånd/stoppassagemedgivande, normalt en tavla åt gången; växlar rätt/kontrollera växlarna bestämmer körsätt och hastighet.
36. Hur hanteras växlingsdvärgsignal, skredvarningssignal och obehörig passage?
	a. Växlingsdvärgsignal i stopp utan medgivande: stanna, anmäl och få stoppassagemedgivande.
	b. Skredvarningsstopplykta kräver infrastrukturförvaltarens tillstånd och tågklarerarens medgivande på blankett 21.
	c. Obehörig signalpunktstavla/stoppvisande dvärgsignal: stanna, rapportera identitet, fortsätt först med föreskrivet skriftligt tillstånd/medgivande.
37. Hur hanteras fel vid plankorsning i E2/E3?
	a. Hyttstopp eller oorderad 20 km/tim-nedsättning: bromsa och signalera ”tåg kommer”; stanna före V-signal i stopp när körning utan besked.
	b. Fortsätt efter stopp först när riskfri passage kontrollerats; fel anmäls snarast; order om fel kräver stopp före korsningen.
	c. Med vägvakt får fortsätta när denne varnat vägtrafiken; högst 40 km/tim vid passage.
	d. E3 särskilt: följ V-försignal/V-signal när de visar stopp; om signalen inte syns ge ljudsignal; felorder på försignal/signal följs särskilt enligt E3-avsnittet.
38. Vad gäller om spärrfärden inte kan ta emot tekniskt körbesked eller tågskyddet får balisfel?
	a. Fordonsfel rapporteras via tillsyningsman; fortsätt enligt skriftligt tillstånd, normalt inte längre än till driftplats/fordon med fungerande system.
	b. Radiobortfall: stanna; skriftligt tillstånd lämnas först när parterna konstaterat att radio inte kan återupprättas.
	c. Balisläsningsfel med nytt tekniskt besked ger färd utan särskild restriktion; utan nytt besked krävs reglerna för saknat besked.
	d. Fel i skiftning medför stopp och rapport; efter rapport till tågklareraren kan färden fortsätta inom körplan medan avhjälpning ordnas.
39. Vilka regler gäller för hjul-, tyfon-, front- och slutsignalfel?
	a. Hårda hjulslag: stanna före driftplats, order högst 10 km/tim in, undersök hjul.
	b. Tyfon/vissla fel: högst hel siktfart och 10 km/tim över ljudsignaltavla.
	c. Frontsignalfel anmäls; god sikt medger fortsatt färd; mörker/dålig sikt kräver avslut om inte ersättningsljus visas, då högst 40 km/tim; varna vid korsningar/personal.
	d. Saknad slutsignal i nattsignaler anmäls och repareras/ersätts; annars avslut snarast, med undantag säkerhetsorder och inga andra spärrfärder på sträckan.
40. Vilka villkor gäller för oplanerad rörelse utan uppsikt?
	a. Förare som även är tillsyningsman får byta riktning om inga andra verksamheter pågår, ingen skyddad plankorsning passeras och signalpunkt inte passeras utan skriftligt tillstånd.
	b. Högst 10 km/tim och ”tåg kommer” omedelbart före start och upprepade gånger.
41. Hur anordnas spärrfärd med hjälpfordon?
	a. Vid begärt hjälpfordon till tåg på linjen eller olycka som kräver banåterställning; ordinarie regler med särskilda undantag.
	b. Kan starta på linjen även om tåg finns på sträckan och från driftplats trots tåg i första block eller motgående tåg.
	c. Körplan anger sträcka och eventuella tåg, inte exakt position; tillsyningsmannen får inte efterforska exakt position.
	d. Innan start återkallar tågklareraren skriftligt berörda tågs körtillstånd; efter insats sker undantransport enligt överenskomna alternativ och tågen får nytt körtillstånd.
42. När får resande medfölja spärrfärd?
	a. Endast vid hjälpfordon, resandeutväxling där hjälpfordon begärts eller tillfälligt researrangemang; anges i körplan.
	b. Tillfälligt arrangemang kräver infrastrukturförvaltarens medgivande, förare främst, broms på första/sista fordonet och inga andra skydd/spärrfärder (undantag undsättning).
	c. Måste planeras med tågskydd; inte direktplaneras; i HMS behövs inte stoppassagemedgivande för blocksignal i stopp; E3 har egna villkor.
43. Vad är D-skydd och vem leder spärrfärd inom det?
	a. Område på huvudspår upplåtet för flera skyddsformer/färder, utan tågfärder; huvudtillsyningsman övertar trafikledningen.
	b. Spärrfärd kan omfatta delområden och avslutas per delområde; högst 40 km/tim; medför dispositionsarbetsplan och följer ändringar/order.
	c. Inom D-skydd E2 använder ”förbikopplat”; E3 använder ”skiftning”; till/från området gäller ordinarie regler.
	d. Starttillstånd av huvudtillsyningsman krävs in; färd till D-skydd anmäls avslutad när helt inne; ut ur området kräver tågklarerarens starttillstånd och avslut hos huvudtillsyningsmannen.
44. Vilka begränsningar gäller spärrfärd utan tågskyddssystem?
	a. Kräver dispens från infrastrukturförvaltaren vid särskilda skäl och anges i körplan/direktplanering; E3 kan ha särskilda infrastrukturförvaltarregler.
45. Vilka system E3-särdrag ska tillsyningsmannen särskilt känna till?
	a. Fordon på huvudspår anmäls före start och separatmarkeras; utebliven anmälan innebär antagande att fordon står kvar.
	b. Före start/avslut redovisas kvarlämnade fordon; småfordon på hinderfrihetsspårledning kräver kortslutning.
	c. Stoppassagemedgivande i skiftning kan omfatta flera signalpunkter/linjetavlor endast om spärrfärdssträcka och driftplatsväg lokalreserverats.
	d. E3 plankorsningsregler för stopp före korsning och systemgräns gäller som särskilt angivet i E3-delen.
46. Vad gäller vid start i E3 med okänd position och skiftning?
	a. Tillsyningsmannen anger första signalpunkt som ska passeras; tågklareraren kontrollerar, matar in position och medger start efter lokalreservering och starttillstånd; tillsyningsmannen repeterar.
""",
    "09hms-sparrfard-system-h-m-s": """Modul 9HMS – Spärrfärd – System H, M och S (giltig från 1 juni 2025)
1. Vad är spärrfärd?
	a. Trafikverksamhet för rörelse i valfri riktning på upplåten sträcka; spärrfärdssättet kan bestå av stor- och småfordon.
	b. Tågklareraren avspärrar bevakningssträckan för att hindra tågs körtillstånd; enbart småfordon kräver särskild hänsyn till spårledning.
2. Hur planeras spärrfärden och vad ingår i dess sträcka?
	a. Järnvägsföretaget gör körplan som trafikledningen godkänner; vid akut behov kan direktplanering ske.
	b. Högst en bevakningssträcka; även rörelser från startplats på driftplats ut till sträckan och åter till slutplats ingår.
3. Vilka uppgifter ska finnas i körplanen?
	a. Sträcka/spår, gränspunkter, start-/slutplats och tider; om gränsdriftplats är stängd, småfordon, enbart småfordon, om tillsyningsman är förare och resande.
	b. Om båda gränsdriftplatser stängda eller färd går in på stängd driftplats ska kontakttågklarerare anges.
	c. Unik beteckning och godkännande av samtliga uppgifter krävs.
4. Hur planeras tidsåtgång och arbete vid sidan av färden?
	a. Minst en minut/km vid säkrad rörelse och två min/km vid siktrörelse.
	b. A-skydd behövs inte för arbete intill spärrfärdssättet på samma spår om tillsyningsman kan överblicka; körplan anger vägskyddsåtgärder och besiktning före avslut.
5. Vilket ansvar har tillsyningsmannen och föraren?
	a. Tillsyningsmannen ansvarar för trafiksäkerhet, kontakter, kännedom om anläggning/geografi och att körplanen stämmer.
	b. Föraren framför fordonen och kan vara tillsyningsman om hen har uppsikt i rörelseriktningen.
	c. Endast spärrfärdspersonal får vara i manövrerande förarhytt utan särskilt medgivande.
6. Vilka gränspunkter får användas i H, M och S?
	a. Entydiga gränser: intilliggande driftplatsers infartssignaler eller linjeplatser; linjeplatsgräns ingår i spärrfärdssträckan.
	b. Uppförande från sidan kräver samråd om lätt identifierbar plats.
7. Vilka grundkrav gäller fordon och last?
	a. Tillsyningsman ansvarar för löpduglighet, sammansättning, broms, ljud/ljus och kontroller före start inklusive kopplingar, last, slutsignal vid nattsignaler och tågsättsuppgifter.
	b. Föraren kontrollerar drivfordon, verksamt/rätt inställt tågskyddssystem när tillämpligt samt broms; inom ATC-arbetsområde ska systemet vara avstängt tills området lämnats eller starta-ATC-tavla nåtts.
	c. Lastprofil, axellast och hastighetsgränser följer linjebok; specialtransport kräver tillstånd.
8. Hur fastställs spärrfärdssättets hastighet?
	a. Lägsta av 70 km/tim, drivfordon/linjebok, långsammaste fordon, bromsförmåga, axellast och säkerhetsorder.
	b. Mata in i tågskyddssystemet före start och vid ändrade förutsättningar.
9. Vilka data och dokument ska tillsyningsmannen kunna uppvisa?
	a. Längd, vikt, bromsegenskaper, axellast över 20 ton och långsammaste fordonets STH.
	b. Giltiga säkerhetsorder, körplan, orderblanketter, linjebok och rätt klocka; tillgängliga dokument ska vara framme och föraren informeras.
10. Vilka samtidiga trafikverksamheter hindrar start eller kräver samråd?
	a. Tåg på sträckan hindrar start på linjen; start från bevakad driftplats kan ske när tåg färdas bort och lämnat första blocksträckan, men inte om återgående pålok finns.
	b. A-, L-, E-skydd eller annan spärrfärd på sträckan kräver samråd; även spår för avslut och gemensam linjeplatsgräns kräver samråd.
	c. Samråd omfattar verksamhet/tider/arbete/fordon, elsäkerhet och överbryggning, farbarhet, vägskydd och andra trafiksäkerhetsrisker; deltagare dokumenterar.
11. Hur görs avstämning före start?
	a. Tillsyningsmannen kontaktar tågklareraren, anger identitet/telefon, sträcka/spår, gränser, start/slut och tider samt småfordon, driftläge, förare och resande vid behov.
	b. Gränspunkter får inte ändras utan ny planering; andra godkända uppgifter ändras efter överenskommelse.
12. Vad kontrollerar tågklareraren för starttillstånd?
	a. Samråd genomförda, order aktuella och sträckan fri från tåg vid start på linjen.
	b. Vid start från driftplats kontrolleras första blocksträckan fri, inget motgående tåg och inget återgående pålok.
	c. Vid fordon från sidan avspärrar och kräver spårledningskortslutning.
13. Hur går starttillstånd till?
	a. Tillsyningsman begär start omedelbart före; tågklareraren ställer om möjligt närmaste huvudsignal till kör, ger och dokumenterar ”Spärrfärd xx får starta”.
	b. Tillsyningsmannen repeterar, dokumenterar, genomför samrådsåtgärder och informerar föraren; vid enbart småfordon anmäler passage av utfartsblocksignal.
	c. Villkorat tillstånd får ange att start får ske när angiven huvudsignal visar kör; tågklareraren avspärrar bevakningssträckan.
14. Vilka hastighetsgränser gäller under spärrfärd?
	a. Lägsta av fordonssättets hastighet, tågskydd, huvudsignal om ATC saknas, hastighetstavla och driftläge.
	b. Halv siktfart på gemensam spärrfärdssträcka/linjeplatsgräns; hel siktfart på A-/L-skydd.
	c. 40 km/tim vid brist på säkerhetsgrepp/förarövervakning, automatisk broms på första/sista fordon, passage av plankorsning med enbart småfordon eller uppsiktsbegränsning; 20 km/tim i särskilt beskrivet begränsat uppsiktsfall.
	d. 30 km/tim om del av sättet är på sidospår; andra nedsättningar gäller också.
15. När räcker förarens uppsikt för hastighet över 40 km/tim?
	a. Förare på främsta fordon med fri sikt, högst ett framförskjutet fordon med fri sikt, eller främre hytt med fri sikt på båda sidor tillsammans med signalkunnig person.
	b. Annars tillsyningsman på främsta/näst främsta fordon med uppsikt och kommunikation/signal-/bromsapparat får ansvara; högst 40 km/tim.
	c. Om hen inte kan vara främre/näst främre och godtagbar uppsikt ändå bedöms möjlig begränsas till 20 km/tim.
16. Vad gäller på bevakad driftplats?
	a. Tillsyningsman kontrollerar växellägen och hinder som vid växling; färdriktning får inte ändras utan tågklarerarens medgivande.
	b. Vid plattformsövergång utan föregående körsignal ska den som håller uppsikt om möjligt bevaka/avspärra; annars stanna före och kontrollera riskfrihet.
	c. Småfordon kräver urkopplad automatisk vägläggning och kontroll att inga vägar är magasinerade; lägg väg, spärra spår eller lokalfrige växlar.
	d. Enbart småfordon som stannar kortsluter spårledning; efter införande på driftplats får färden inte återgå utan tågklarerarens medgivande.
17. Vad gäller vid plankorsning?
	a. Spärrfärdssättet ska kunna stanna före vägskydd om V-signal inte visar ”passera”.
18. Hur hanteras byte av tillsyningsman?
	a. Frånträdande informerar om körplan, aktuella samråd och gällande säkerhetsorder.
	b. Tillträdande dokumenterar/övertar samråd, kvitterar order och meddelar tågklareraren; båda dokumenterar avlösningstid.
	c. Om ansvar för A-/E-skydd fortsätter, samråder tillträdande spärrfärdstillsyningsman med skyddets tillsyningsman.
19. Vilka villkor gäller uppställning och uppdelning?
	a. Avställda fordon på huvudspår säkras mot rullning; nära vägskydd vidtas åtgärd så väg inte spärras i onödan.
	b. Högst fyra rörliga grupper, alla sammankopplade vid driftplatsin-/utfart, max 500 m mellan närliggande grupper och högst halv siktfart.
	c. Varje grupp har förare och vid behov signalgivare som tar över uppsikten/hastighetsansvaret.
20. Vad gäller vid systemgräns in till E2?
	a. Radiokontakt senast vid radiosignaleringstavla om verksamt system används; tekniskt besked krävs för att passera systemgränstavla.
	b. Om radio/tekniskt besked saknas krävs skriftligt tillstånd; E3 har motsvarande grundregel.
21. Vad måste göras innan spärrfärden avslutas?
	a. Arbetsplats lämnas farbar; ändringar mot linjebok rapporteras; brister hindrar avslut till infrastrukturförvaltaren gett åtgärdsbesked.
	b. Annan avslutsplats än körplan anmäls snarast.
22. Vilka krav gäller avslut på driftplats och linjen?
	a. På driftplats tas alla fordon bort från bevakningssträckans huvudspår.
	b. På linjen tas fordon bort från huvudspår, ställs hinderfritt vid sidan eller i skyddat sidospår och säkras mot rullning.
	c. Ny spärrfärd kan fortsätta direkt om starttillstånd till den nya erhållits före den gamlas avslut.
23. Vad kontrolleras och dokumenteras i avslutsanmälan?
	a. Besiktningar slutförda, inga hinder/farliga föremål kvar och vägskydd återställt; tillsyningsman anmäler beteckning och tid.
	b. Tågklareraren repeterar, återtar reserverat spår, häver avspärrning om ingen annan verksamhet pågår och dokumenterar; tillsyningsmannen dokumenterar också tiden.
24. Vilken särskild skyddsåtgärd gäller efter spärrfärd med enbart småfordon?
	a. Om sättet inte förs undan från huvudspår direkt på driftplats kortsluts spårledningen; bryts först precis före undanröjande/ny färd.
25. När får spärrfärd direktplaneras?
	a. Vid kort varsel som hindrar förplanering, men inte för tillfälliga researrangemang.
	b. Tillsyningsmannen upprättar körplan; tågklareraren samordnar uppgifter, unik beteckning och tider; därefter gäller samråd och starttillstånd.
26. Hur stoppas en spärrfärd som har tekniskt körbesked?
	a. Tågklareraren återtar i första hand beskedet; nödstopp används vid nödsituation om återtag inte går.
	b. Annars ges skriftlig order ”stå stilla” efter att tågklareraren förvissat sig om stillastående; fortsatt färd kräver upphävandeorder.
	c. Tågvägslåsning får inte hävas före återtaget besked/order och verifierat stopp, med angivet undantag efter passage av utfartstavla.
27. Hur ska spärrfärden reagera på stoppbesked?
	a. Stanna genast vid A-signal, rangersignal, blinkande frontljus, rörlig stoppsignal eller förlorat tekniskt besked.
	b. Oväntat stopp vid säkrad rörelse: stanna före om möjligt, annars snarast efter; vid siktrörelse kunna stanna före.
	c. Vid stopp efter nödstopp följs särskilda regler; tillsyningsmannen anmäler stopp/saknat besked om orsaken inte är uppenbar.
28. Vilka huvudregler gäller skriftligt tillstånd när tekniskt besked saknas?
	a. Kräver skriftligt tillstånd och uppfyllda villkor i modul 17E; tillsyningsman känner till nästa signalpunktstavla.
	b. Okänd position vid tavla hanteras med blankett 07 efter starttillstånd, rimlighetskontroll, inmatad position och reserverad tågväg.
	c. Efter nödstopp krävs blankett 02; vid återtagen order krävs blankett 04.
	d. I andra fall används blankett 01; normalt stoppassagemedgivande en tavla åt gången; växlar ”rätt” bara när verifierat och låsta, annars kontrolleras.
29. Vad gäller för växlar vid skriftligt tillstånd?
	a. Tillsyningsman/ förare följer besked: hel siktfart om växlar rätt, halv siktfart på säkert växelfritt spår och krypfart genom växlar vid kontrollorder.
	b. Motväxel kontrolleras från marken innan fordon går in; medväxel enligt företagsregler.
	c. Dvärgsignal lodrätt/snett vänster ersätter kontroll på dvärgsignalsträckan; hel/halv siktfart efter respektive besked.
30. Hur hanteras signaler som visar stopp?
	a. Växlingsdvärgsignal i stopp kräver stopp och kontakt om medgivande saknas; flera dvärgsignaler kan omfattas av medgivande.
	b. Skredvarningsstopplykta kräver infrastrukturförvaltarens tillstånd och tågklarerarens medgivande/blankett 21.
	c. Obehörig passage av signalpunkt eller stoppvisande signal kräver stopp, rapport och medgivande innan fortsättning.
31. Vilka regler gäller vid plankorsning i H/M/S?
	a. Vid V-försignal/V-signal stopp före korsning ska bromsning och ”tåg kommer” ske; om V-signal går till passera kan bromsning hävas.
	b. Stanna före korsning, kontrollera riskfri passage och upprepa ljudsignal fram till korsningen; fel anmäls snarast.
	c. Vid order om fel: stanna före korsningen, kontrollera hinder och signalera; med vägvakt får fortsätta när denne varnat vägtrafik. Högst 40 km/tim över korsningen.
32. Hur hanteras balisfel/tågskyddsfel?
	a. Balisinformationsfel med bortfall huvudbesked: bromsa, vid behov stanna och följ restriktiva besked; på driftplats kör som om föregående signal visat ”kör 40, varsamhet”, på linjen kunna stanna vid nästa huvudsignal.
	b. Fel känt genom order följer signalbesked; larm med huvudbesked kvar ger ingen särskild restriktion; anmäl fel snarast med tillgängliga detaljer.
	c. Balisöverensstämmelsefel: följ mer restriktiv information; systemnödbroms/”stoppsignal passerad” hanteras som passage av huvudsignal i stopp.
	d. Fordonssystemfel: bromsa till stopp; efter kontroll får framföras till nästa driftplats för åtgärd/fordonsbyte.
33. Vilka åtgärder gäller vid hjul-, ljudsignal-, front- och slutsignalfel?
	a. Hårda hjulslag: stopp före driftplats och order om högst 10 km/tim in; hjul undersöks.
	b. Fel på tyfon/vissla: högst hel siktfart; högst 10 km/tim över ljudsignaltavla.
	c. Frontsignalfel anmäls; god sikt medger fortsättning; mörker/dålig sikt avsluta om inte ersättningsljus, då max 40 km/tim; varna vid korsningar/personal.
	d. Saknad slutsignal i mörker anmäls och ersätts/repareras; annars avsluta, utom om tågklareraren ger säkerhetsorder och inga andra spärrfärder finns.
34. När får spärrfärd med förare/tillsyningsman samma person gå oplanerat utan uppsikt?
	a. Bara vid oförutsett riktningsbyte, inga andra trafikverksamheter, ingen vägskyddskorsning och ingen huvudsignal passeras utan tågklarerartillstånd.
	b. Högst 10 km/tim; ”tåg kommer” före start och upprepade gånger.
35. Hur fungerar återgående pålok?
	a. Framförs som spärrfärd efter påskjutning till gränsdriftplats, men varken körplan eller starttillstånd behövs; säkerhetsorder beskriver förfarandet.
	b. Föraren är alltid tillsyningsman; färden börjar när påloket lämnar tåget på angiven plats.
36. Hur anordnas spärrfärd med hjälpfordon och hur får tåg fortsätta efter hjälp?
	a. Till begärt tåghjälp på linjen eller efter olycka; kan starta trots tåg på sträckan/blocken; exakt tågläge får inte efterforskas.
	b. Körplan anger bevakningssträcka och tåg; tågklareraren återkallar skriftligt körtillstånd innan start.
	c. Efter insats sammankopplas/undantransporteras hjälpfordon och tåg enligt ett av ordinarie alternativen; återstående tåg behöver nytt körtillstånd.
37. När kan resande medfölja spärrfärd?
	a. Hjälpfordon, resandeutväxling där hjälpfordon begärts, eller tillfälligt researrangemang; anges i körplan.
	b. Tillfälligt arrangemang kräver infrastrukturförvaltarens tillstånd, förare främst, automatbroms första/sista fordon och ingen annan skyddsverksamhet/spärrfärd på sträckan (undantag undsättning).
	c. Resandeupplägg får inte direktplaneras och ska planeras så stoppassagemedgivande för blocksignal inte behövs.
38. Vad krävs för spärrfärd inom D-skydd?
	a. Huvudtillsyningsman övertar tågklarerarens uppgifter; dispositionsarbetsplan med delområden gäller.
	b. Högst 40 km/tim; dispositionsarbetsplan medförs och tillstånd ges för ett/flera delområden.
	c. I H/M/S används ordinarie spärrfärdsregler; signalgränser och passage in/ut kräver respektive starttillstånd och avslutsanmälan.
""",
