import json
import os
import random
import time
from collections import defaultdict
from datetime import datetime

STATS_FILE = "quiz_stats.json"

# ------------------------------------------------------------
# Hjälpfunktion för att bygga frågor
# ------------------------------------------------------------
def q(category, difficulty, question, correct, wrong, explanation):
    return {
        "category": category,
        "difficulty": difficulty,
        "question": question,
        "correct": correct,
        "wrong": wrong,
        "explanation": explanation,
    }

# ------------------------------------------------------------
# FRÅGEBANK
# 90 frågor inom statistik, ML, neurala nätverk och dataströmmar
# ------------------------------------------------------------
QUESTIONS = [
    # ==================== STATISTIK ====================
    q("Statistik", "Lätt",
      "Vad är en viktig skillnad mellan parametrisk och icke-parametrisk statistik?",
      "Parametriska metoder bygger ofta på antaganden om populationens fördelning.",
      ["Icke-parametriska metoder kräver alltid normalfördelning.",
       "Parametriska metoder kan bara användas på kategoriska data.",
       "Det finns ingen principiell skillnad mellan dem."],
      "Parametriska metoder gör ofta antaganden om exempelvis normalfördelning och parametrar som medelvärde och varians."),

    q("Statistik", "Lätt",
      "Vilket av följande är ett parametriskt test?",
      "t-test",
      ["Mann-Whitney U-test", "Kruskal-Wallis-test", "Spearmans rangkorrelation"],
      "t-test är parametriskt och används ofta för att jämföra medelvärden."),

    q("Statistik", "Lätt",
      "Vilket av följande är ett icke-parametriskt test?",
      "Mann-Whitney U-test",
      ["Oberoende t-test", "ANOVA", "Pearsons korrelation"],
      "Mann-Whitney U-test är ett vanligt icke-parametriskt alternativ till oberoende t-test."),

    q("Statistik", "Medel",
      "Du jämför två oberoende grupper. Data är kraftigt snedfördelad och stickprovet är litet. Vilket test är ofta lämpligt?",
      "Mann-Whitney U-test",
      ["Paired t-test", "Pearsons korrelation", "PCA"],
      "Mann-Whitney U-test kräver inte normalfördelning på samma sätt som ett parametriskt t-test."),

    q("Statistik", "Medel",
      "Du vill jämföra medelvärdet i tre oberoende grupper och parametriska antaganden är rimliga. Vilket test passar bäst?",
      "Envägs-ANOVA",
      ["Mann-Whitney U-test", "Paired t-test", "Spearmans korrelation"],
      "ANOVA används för att jämföra medelvärden mellan fler än två grupper."),

    q("Statistik", "Medel",
      "Vilket icke-parametriskt test är ett vanligt alternativ till envägs-ANOVA för oberoende grupper?",
      "Kruskal-Wallis-test",
      ["Wilcoxon signed-rank", "Pearsons korrelation", "Chi-två-test"],
      "Kruskal-Wallis används för jämförelser mellan flera oberoende grupper utan samma parametriska antaganden som ANOVA."),

    q("Statistik", "Lätt",
      "Varför räcker det inte att visuellt jämföra två stapelhöjder för att avgöra om skillnaden är statistiskt säkerställd?",
      "Den observerade skillnaden kan bero på slumpmässig variation.",
      ["Stapeldiagram kan inte visa numeriska värden.",
       "Staplar får aldrig ha olika höjd.",
       "Statistiska test används bara för textdata."],
      "Ett diagram visar en observerad skillnad men inte hur sannolik skillnaden är givet slumpvariation."),

    q("Statistik", "Medel",
      "Vad beskriver ett p-värde i en klassisk hypotesprövning bäst?",
      "Hur förenliga data är med nollhypotesen, uttryckt som sannolikheten för lika eller mer extrema data under nollhypotesen.",
      ["Sannolikheten att nollhypotesen är sann.",
       "Sannolikheten att forskningshypotesen är sann.",
       "Storleken på effekten i populationen."],
      "P-värdet är inte sannolikheten att hypotesen är sann, utan beräknas under antagandet att nollhypotesen gäller."),

    q("Statistik", "Svår",
      "Ett resultat har p = 0,03 och signifikansnivån är 0,05. Vad är korrekt?",
      "Resultatet betraktas som statistiskt signifikant vid 5 %-nivån.",
      ["Nollhypotesen är bevisad falsk.",
       "Effekten är garanterat praktiskt viktig.",
       "Det finns exakt 3 % risk att resultatet beror på slumpen."],
      "p < 0,05 innebär statistisk signifikans enligt den valda tröskeln, men säger inte att effekten är stor eller viktig."),

    q("Statistik", "Medel",
      "Vad är skillnaden mellan statistisk signifikans och praktisk betydelse?",
      "Statistisk signifikans handlar om evidens mot nollhypotesen, medan praktisk betydelse handlar om effektens faktiska storlek och relevans.",
      ["De betyder exakt samma sak.",
       "Praktisk betydelse avgörs endast av p-värdet.",
       "Statistisk signifikans gäller bara maskininlärning."],
      "En mycket liten effekt kan bli statistiskt signifikant i stora stickprov utan att vara praktiskt viktig."),

    q("Statistik", "Medel",
      "Vilket mått hjälper dig bedöma hur stor en skillnad är, snarare än bara om den är statistiskt signifikant?",
      "Effektstorlek",
      ["p-värde enbart", "Stickprovs-ID", "Antal kolumner"],
      "Effektstorlek, till exempel Cohen's d, beskriver storleken på en effekt."),

    q("Statistik", "Svår",
      "Vad händer generellt med ett konfidensintervall när stickprovsstorleken ökar, allt annat lika?",
      "Det tenderar att bli smalare.",
      ["Det blir alltid bredare.", "Det försvinner helt.", "Det måste centreras kring noll."],
      "Större stickprov ger ofta mer precisa skattningar och därmed smalare konfidensintervall."),

    q("Statistik", "Medel",
      "Vilken korrelationsmetod är ofta lämplig för monoton men inte nödvändigtvis linjär relation eller ordinaldata?",
      "Spearmans rangkorrelation",
      ["Pearsons korrelation", "ANOVA", "Kaplan-Meier"],
      "Spearman arbetar med rangordningar och kräver inte ett linjärt samband på samma sätt som Pearson."),

    q("Statistik", "Svår",
      "När är paired t-test mer lämpligt än independent t-test?",
      "När observationerna är parade, exempelvis samma personer före och efter en behandling.",
      ["När grupperna består av helt olika personer.",
       "När utfallet är kategoriskt med tre klasser.",
       "När man vill göra klustring."],
      "Paired t-test används när observationer hör ihop parvis."),

    q("Statistik", "Svår",
      "Du testar många hypoteser samtidigt. Vilket problem ökar om du inte korrigerar för multipla tester?",
      "Risken för falskt positiva resultat.",
      ["Risken att datasetet blir mindre.", "Risken att data blir normalfördelad.", "Risken att modellen blir unsupervised."],
      "Ju fler tester som görs, desto större blir sannolikheten att minst ett resultat blir signifikant av slump."),

    # ==================== DATA / EDA ====================
    q("Data & EDA", "Lätt",
      "Vad är ett bra första steg när du får ett helt nytt dataset?",
      "Inspektera struktur, variabler, datatyper och datakvalitet.",
      ["Träna XGBoost direkt.", "Ta bort alla rader med saknade värden.", "Göra Grid Search innan du tittat på datan."],
      "Först bör man förstå datasetets innehåll och kvalitet innan modellering."),

    q("Data & EDA", "Medel",
      "Vilken arbetsordning är mest rimlig för ett nytt ML-projekt?",
      "Problemförståelse → dataförståelse → preprocessing → modellering → utvärdering.",
      ["Modellering → datainsamling → problemdefinition.",
       "Grid Search → PCA → problemdefinition.",
       "Utvärdering → datarensning → datainsamling."],
      "En strukturerad process börjar med att förstå problemet och datan."),

    q("Data & EDA", "Medel",
      "Varför bör man undersöka saknade värden innan man väljer hur de ska hanteras?",
      "För att mönstret och orsaken till saknade värden kan påverka vilken metod som är lämplig.",
      ["För att alla saknade värden alltid ska ersättas med noll.",
       "För att saknade värden alltid betyder felaktig data.",
       "För att modeller inte kan tränas på numeriska variabler."],
      "Missingness kan vara slumpmässig eller systematisk och kräver därför olika behandling."),

    q("Data & EDA", "Svår",
      "Varför är dataläckage ett problem?",
      "Information som inte borde vara tillgänglig vid prediktionstid kan läcka in i träningen och ge orealistiskt bra resultat.",
      ["Det gör alltid modellen långsammare men mer korrekt.",
       "Det påverkar bara lagringsutrymme.",
       "Det uppstår endast i unsupervised learning."],
      "Dataläckage gör utvärderingen missvisande eftersom modellen får tillgång till information den inte skulle ha i verkligheten."),

    q("Data & EDA", "Medel",
      "Varför delar man ofta data i tränings- och testdata?",
      "För att kunna utvärdera modellen på observationer den inte tränats på.",
      ["För att göra datasetet större.", "För att undvika att använda features.", "För att normalfördela data automatiskt."],
      "Testdata används som en mer realistisk uppskattning av generaliseringsförmåga."),

    q("Data & EDA", "Svår",
      "När bör standardisering normalt göras i en train/test-process?",
      "Fit på träningsdata och sedan transform på både tränings- och testdata.",
      ["Fit på hela datasetet före split.", "Endast på testdata.", "Efter att testresultatet rapporterats."],
      "Att fit:a preprocessing på hela datasetet kan läcka information från testdata."),

    q("Data & EDA", "Medel",
      "Vad är en outlier?",
      "En observation som avviker tydligt från huvuddelen av observationerna.",
      ["En kolumn med text.", "En saknad rubrik.", "En feature med exakt medelvärde."],
      "Outliers är extrema eller ovanliga observationer och kan vara både riktiga och felaktiga."),

    q("Data & EDA", "Svår",
      "Varför bör man inte automatiskt radera alla outliers?",
      "De kan representera verkliga och viktiga fall snarare än fel.",
      ["Outliers förbättrar alltid alla modeller.",
       "Outliers finns bara i kategorisk data.",
       "Outliers går inte att upptäcka."],
      "En extrem observation kan vara affärsmässigt eller vetenskapligt viktig."),

    q("Data & EDA", "Medel",
      "Vad är huvudsyftet med EDA, Exploratory Data Analysis?",
      "Att förstå struktur, relationer, fördelningar och kvalitetsproblem i data.",
      ["Att alltid välja Random Forest.", "Att ersätta testdata.", "Att skapa labels automatiskt."],
      "EDA hjälper till att förstå data innan formell modellering."),

    q("Data & EDA", "Svår",
      "Vilket problem kan uppstå om en kategorisk variabel får helt nya kategorier i test- eller produktionsdata?",
      "Kodningen måste kunna hantera tidigare okända kategorier.",
      ["Modellen blir automatiskt ett neuralt nätverk.",
       "Alla numeriska variabler försvinner.",
       "Accuracy blir alltid 100 %."],
      "Preprocessing bör konfigureras så att okända kategorier inte kraschar pipeline eller feltolkas."),

    # ==================== DIMENSIONSREDUKTION / UNSUPERVISED ====================
    q("Unsupervised ML", "Lätt",
      "Vad innebär unsupervised machine learning?",
      "Modellen söker mönster eller struktur utan givna mål-etiketter.",
      ["Modellen tränas alltid med känt facit.",
       "Modellen kan endast användas för bilder.",
       "Modellen behöver ingen data."],
      "Unsupervised learning används när det saknas en explicit target/label."),

    q("Unsupervised ML", "Lätt",
      "Vilken metod är en klustringsalgoritm?",
      "K-means",
      ["Logistic Regression", "Linear Regression", "Random Forest Classifier"],
      "K-means grupperar observationer i kluster."),

    q("Unsupervised ML", "Medel",
      "Vad försöker K-means minimera?",
      "Avståndet mellan observationer och deras respektive klustercentrum.",
      ["Antalet features till exakt två.",
       "Antalet klasser i target.",
       "p-värdet i en regressionsmodell."],
      "K-means optimerar inom-kluster-variationen, ofta baserat på kvadrerade euklidiska avstånd."),

    q("Unsupervised ML", "Medel",
      "Vilken viktig parameter måste normalt väljas i K-means?",
      "Antalet kluster, K.",
      ["Antalet labels i testdata.", "Signifikansnivån.", "Antalet HTTP-anrop."],
      "K måste normalt bestämmas i förväg eller väljas med hjälp av exempelvis elbow- eller silhouette-analys."),

    q("Unsupervised ML", "Svår",
      "Vilken fördel har DBSCAN jämfört med K-means?",
      "DBSCAN kan hitta kluster med oregelbunden form och identifiera brus utan att K måste anges direkt.",
      ["DBSCAN kräver alltid exakt två kluster.",
       "DBSCAN är en supervised algoritm.",
       "DBSCAN kan bara användas för regression."],
      "DBSCAN är densitetsbaserad och kan hantera mer komplexa klusterformer."),

    q("Unsupervised ML", "Medel",
      "Vad är hierarchical clustering?",
      "En metod som bygger en hierarki av kluster som ofta visualiseras med ett dendrogram.",
      ["En regressionsmodell.", "En metod för survival analysis.", "En aktiveringsfunktion."],
      "Hierarkisk klustring bygger stegvis upp eller delar upp kluster."),

    q("Dimensionsreduktion", "Lätt",
      "Varför används dimensionsreduktion?",
      "För att representera data med färre dimensioner samtidigt som viktig struktur försöker bevaras.",
      ["För att alltid skapa fler features.", "För att ersätta all statistik.", "För att göra alla targets binära."],
      "Dimensionsreduktion kan förenkla data, visualisering och ibland modellering."),

    q("Dimensionsreduktion", "Lätt",
      "Vilken metod är en klassisk linjär dimensionsreduktionsmetod?",
      "PCA",
      ["K-means", "XGBoost", "Kafka"],
      "PCA hittar nya ortogonala komponenter som fångar mycket av variationen."),

    q("Dimensionsreduktion", "Medel",
      "Vad representerar den första huvudkomponenten i PCA?",
      "Den riktning i datan som förklarar så mycket varians som möjligt.",
      ["Den första originalkolumnen.", "Targetvariabeln.", "Den minst viktiga observationen."],
      "PCA roterar koordinatsystemet till riktningar med hög varians."),

    q("Dimensionsreduktion", "Svår",
      "Varför standardiserar man ofta features före PCA?",
      "För att variabler med stora skalor annars kan dominera variansen.",
      ["För att PCA kräver kategoriska labels.",
       "För att standardisering skapar fler observationer.",
       "För att PCA annars blir supervised."],
      "PCA är känsligt för skala eftersom metoden bygger på varians."),

    q("Dimensionsreduktion", "Medel",
      "Vilken beskrivning passar bäst på t-SNE?",
      "En icke-linjär metod som ofta används för visualisering av högdimensionell data.",
      ["En logistisk regressionsmetod.", "Ett signifikanstest.", "En streamingplattform."],
      "t-SNE försöker bevara lokala grannskapsrelationer i en lågdimensionell representation."),

    q("Dimensionsreduktion", "Svår",
      "Vad bör man vara försiktig med när man tolkar avstånd mellan separata grupper i en t-SNE-plot?",
      "Globala avstånd och klusterstorlekar kan vara missvisande.",
      ["t-SNE visar alltid exakta euklidiska avstånd från originalrummet.",
       "t-SNE kan bara visa två datapunkter.",
       "t-SNE är deterministiskt oavsett inställningar."],
      "t-SNE är främst bra på lokal struktur; global geometri kan förvrängas."),

    # ==================== SUPERVISED ML ====================
    q("Supervised ML", "Lätt",
      "Vad innebär supervised machine learning?",
      "Modellen tränas med inputdata och ett känt målutfall.",
      ["Modellen saknar alltid target.", "Modellen används bara för klustring.", "Modellen kan tränas utan exempel."],
      "Supervised learning lär en funktion från features till ett känt target."),

    q("Supervised ML", "Medel",
      "Vilken kombination innehåller bara vanliga supervised learning-algoritmer?",
      "Random Forest, Logistic Regression och XGBoost",
      ["PCA, K-means och t-SNE",
       "DBSCAN, PCA och K-means",
       "Kafka, PCA och Logistic Regression"],
      "De tre modellerna i det korrekta alternativet kan tränas mot ett känt target."),

    q("Supervised ML", "Lätt",
      "Vad är huvudskillnaden mellan klassificering och regression?",
      "Klassificering predicerar kategorier medan regression predicerar numeriska värden.",
      ["Regression saknar target.", "Klassificering kan bara användas på bilder.", "Det finns ingen skillnad."],
      "Exempel: spam/inte spam är klassificering; huspris är regression."),

    q("Supervised ML", "Medel",
      "Vilket problem är bäst formulerat som klassificering?",
      "Förutsäga om en kund kommer säga upp sitt abonnemang.",
      ["Förutsäga exakt försäljningsbelopp nästa månad.",
       "Förutsäga temperatur i grader.",
       "Förutsäga en bostads marknadspris i kronor."],
      "Churn som ja/nej är ett kategoriskt target."),

    q("Supervised ML", "Medel",
      "Vilket problem är bäst formulerat som regression?",
      "Förutsäga nästa månads försäljning i kronor.",
      ["Spam eller inte spam.", "Hund eller katt.", "Sjuk eller frisk."],
      "Ett kontinuerligt numeriskt utfall passar regression."),

    q("Supervised ML", "Svår",
      "Vad betyder att en modell överanpassar, overfitting?",
      "Den lär sig träningsdata mycket väl men generaliserar dåligt till nya data.",
      ["Den presterar lika dåligt på träning och test.",
       "Den har för få features per definition.",
       "Den är alltid linjär."],
      "Overfitting uppstår när modellen fångar brus och detaljer som inte generaliserar."),

    q("Supervised ML", "Svår",
      "Vad betyder underfitting?",
      "Modellen är för enkel eller otillräckligt tränad för att fånga relevanta mönster.",
      ["Modellen presterar perfekt på träning men dåligt på test.",
       "Modellen har för många datapunkter.",
       "Modellen använder cross-validation."],
      "Underfitting ger ofta låg prestanda både på tränings- och testdata."),

    q("Supervised ML", "Svår",
      "Vad är syftet med cross-validation?",
      "Att uppskatta modellens generalisering mer robust genom flera train/validation-delningar.",
      ["Att ersätta targetvariabeln.", "Att skapa fler features.", "Att garantera 100 % accuracy."],
      "Cross-validation minskar beroendet av en enda slumpmässig train/validation-split."),

    # ==================== LOGISTISK REGRESSION ====================
    q("Logistisk regression", "Lätt",
      "Vad används logistisk regression främst till?",
      "Klassificering, ofta binär klassificering.",
      ["Dimensionsreduktion", "Klustring", "Streaming"],
      "Logistisk regression modellerar sannolikheten för ett kategoriskt utfall."),

    q("Logistisk regression", "Medel",
      "Vilket utfall passar bäst för binär logistisk regression?",
      "Kund lämnar företaget: ja eller nej.",
      ["Kundens exakta årsinkomst.", "Antal kluster i data.", "Tvådimensionella PCA-koordinater."],
      "Binär logistisk regression används när target har två klasser."),

    q("Logistisk regression", "Medel",
      "Vilken funktion används klassiskt för att omvandla modellens linjära output till ett värde mellan 0 och 1?",
      "Sigmoidfunktionen",
      ["ReLU", "Softplus enbart", "K-means"],
      "Sigmoidfunktionen mappar ett reellt tal till intervallet 0–1."),

    q("Logistisk regression", "Svår",
      "Vad modelleras linjärt i klassisk logistisk regression?",
      "Log-oddsen för den positiva klassen.",
      ["Själva klassetiketten direkt.", "Antalet datapunkter.", "Accuracy på testdata."],
      "Logistisk regression antar ett linjärt samband mellan features och log-odds."),

    q("Logistisk regression", "Svår",
      "Om en logistisk modell ger sannolikheten 0,72 och tröskeln är 0,5, vilken klass väljs normalt?",
      "Den positiva klassen.",
      ["Den negativa klassen.", "Ingen klass kan väljas.", "Båda klasserna samtidigt."],
      "Vid en tröskel på 0,5 klassificeras sannolikheter över 0,5 normalt som positiv klass."),

    # ==================== KLASSIFICERINGSMÅTT ====================
    q("Modellutvärdering", "Lätt",
      "Vad beskriver accuracy?",
      "Andelen av alla prediktioner som var korrekta.",
      ["Andelen positiva prediktioner som var korrekta.",
       "Andelen verkligt positiva som hittades.",
       "Antalet features."],
      "Accuracy = korrekta prediktioner / alla prediktioner."),

    q("Modellutvärdering", "Lätt",
      "Vad beskriver precision?",
      "Andelen av modellens positiva prediktioner som faktiskt var positiva.",
      ["Andelen av alla observationer som är positiva.",
       "Andelen verkligt positiva som hittades.",
       "Andelen korrekta negativa endast."],
      "Precision = TP / (TP + FP)."),

    q("Modellutvärdering", "Lätt",
      "Vad beskriver recall?",
      "Andelen av de verkligt positiva fallen som modellen hittade.",
      ["Andelen positiva prediktioner som var korrekta.",
       "Andelen datapunkter i träning.",
       "Andelen features med hög importance."],
      "Recall = TP / (TP + FN)."),

    q("Modellutvärdering", "Medel",
      "När kan accuracy vara missvisande?",
      "När klasserna är kraftigt obalanserade.",
      ["När alla features är numeriska.", "När modellen är linjär.", "När datasetet innehåller fler än 100 rader."],
      "En modell kan få hög accuracy genom att nästan alltid välja majoritetsklassen."),

    q("Modellutvärdering", "Medel",
      "I ett medicinskt screeningtest där det är mycket dyrt att missa sjuka patienter, vilket mått vill man ofta prioritera?",
      "Recall",
      ["Precision enbart", "R-squared", "Silhouette score"],
      "Hög recall minimerar falskt negativa bland de verkligt positiva."),

    q("Modellutvärdering", "Medel",
      "I ett spamfilter där falska positiva innebär att viktiga mejl hamnar i spam, vilket mått är ofta särskilt viktigt?",
      "Precision för spam-klassen",
      ["Recall enbart oavsett konsekvens", "R-squared", "MSE"],
      "Hög precision innebär att en stor andel av det som klassas som spam faktiskt är spam."),

    q("Modellutvärdering", "Svår",
      "Vad är F1-score?",
      "Det harmoniska medelvärdet av precision och recall.",
      ["Det aritmetiska medelvärdet av accuracy och loss.",
       "Samma sak som ROC-AUC.",
       "Andelen true negatives."],
      "F1 kombinerar precision och recall och straffar obalans mellan dem."),

    q("Modellutvärdering", "Svår",
      "Vad visar en confusion matrix?",
      "Antalet true positives, true negatives, false positives och false negatives.",
      ["Endast modellens träningsförlust.",
       "Feature importance.",
       "Antalet hyperparametrar."],
      "Confusion matrix visar hur modellens klassprediktioner fördelar sig mot verkliga klasser."),

    q("Modellutvärdering", "Svår",
      "Vad sammanfattar en classification report vanligtvis?",
      "Precision, recall, F1-score och support per klass.",
      ["Endast accuracy.", "Endast modellens hyperparametrar.", "PCA-komponenternas varians."],
      "I exempelvis scikit-learn innehåller rapporten precision, recall, F1 och support."),

    # ==================== SURVIVAL ====================
    q("Survival analysis", "Lätt",
      "Vad analyserar survival analysis främst?",
      "Tid tills en händelse inträffar.",
      ["Endast kategoriska features.", "Kluster utan target.", "Bildklassificering."],
      "Överlevnadsanalys fokuserar på time-to-event-data."),

    q("Survival analysis", "Medel",
      "Vad betyder censurering i survival analysis?",
      "Att den exakta händelsetiden inte observerats för vissa individer.",
      ["Att observationen alltid är felaktig.",
       "Att alla data måste tas bort.",
       "Att target har fler än två klasser."],
      "Exempelvis kan en patient fortfarande leva när studien avslutas."),

    q("Survival analysis", "Medel",
      "Vilken metod används ofta för att uppskatta en överlevnadskurva?",
      "Kaplan-Meier-estimatorn",
      ["K-means", "PCA", "Grid Search"],
      "Kaplan-Meier uppskattar sannolikheten att överleva längre än olika tidpunkter."),

    q("Survival analysis", "Svår",
      "Vilken modell används ofta för att analysera hur covariates påverkar hazard över tid?",
      "Cox proportional hazards-modellen",
      ["K-means", "Random Forest Classifier enbart", "Ordinary PCA"],
      "Cox-modellen relaterar features till hazard utan att specificera baseline hazard parametriskt."),

    q("Survival analysis", "Medel",
      "Vilket är ett typiskt survival analysis-problem utanför sjukvård?",
      "Tid tills en maskin går sönder.",
      ["Klassificera en bild som hund eller katt.",
       "Reducera 100 features till två.",
       "Beräkna medelvärdet av en kolumn."],
      "Time-to-failure är ett klassiskt område för survival/reliability analysis."),

    # ==================== BESLUTSTRÄD / ENSEMBLES ====================
    q("Trädmodeller", "Lätt",
      "Hur fungerar ett beslutsträd i stora drag?",
      "Det delar stegvis upp data baserat på villkor på features.",
      ["Det grupperar alltid data utan target.",
       "Det använder convolution-filter.",
       "Det kräver en Kafka-broker."],
      "Observationen följer beslut genom trädet tills den når ett löv."),

    q("Trädmodeller", "Medel",
      "Vad representerar ett löv i ett beslutsträd?",
      "En slutlig prediktion eller output.",
      ["En ny feature.", "En train/test-split.", "En aktiveringsfunktion."],
      "Löv innehåller modellens slutliga prediktion för observationer som hamnar där."),

    q("Trädmodeller", "Svår",
      "Varför kan mycket djupa beslutsträd vara problematiska?",
      "De riskerar att överanpassa träningsdata.",
      ["De kan aldrig göra prediktioner.", "De blir alltid linjära.", "De kräver osupervised labels."],
      "Djupa träd kan fånga brus och små detaljer i träningsdata."),

    q("Random Forest & XGBoost", "Lätt",
      "Vad är en viktig skillnad mellan Random Forest och XGBoost?",
      "Random Forest bygger många träd relativt oberoende, medan XGBoost bygger träd sekventiellt.",
      ["Random Forest använder inga träd.", "XGBoost är en klustringsalgoritm.", "De är exakt samma metod."],
      "Random Forest bygger på bagging medan XGBoost bygger på boosting."),

    q("Random Forest & XGBoost", "Medel",
      "Hur kombineras prediktioner typiskt i Random Forest-klassificering?",
      "Genom att kombinera många träds röster, ofta majoritetsröstning.",
      ["Endast det första trädet används.",
       "Alla träd måste ge exakt samma output.",
       "Genom PCA."],
      "Random Forest aggregerar prediktioner från flera träd."),

    q("Random Forest & XGBoost", "Medel",
      "Vad är grundidén bakom boosting?",
      "Nya modeller byggs sekventiellt för att förbättra ensemblemodellens tidigare fel.",
      ["Alla träd tränas helt oberoende och ignorerar tidigare modeller.",
       "Target tas bort före träningen.",
       "Endast ett enda träd används."],
      "Boosting förbättrar modellen stegvis."),

    q("Random Forest & XGBoost", "Svår",
      "Vilken ensembleprincip är starkast förknippad med Random Forest?",
      "Bagging",
      ["Boosting", "Clustering", "Dimensionality reduction"],
      "Random Forest använder bootstrap-sampling och flera relativt oberoende träd."),

    q("Random Forest & XGBoost", "Svår",
      "Vilken ensembleprincip är starkast förknippad med XGBoost?",
      "Gradient boosting",
      ["Bagging utan sekventiell förbättring", "K-means", "Hierarchical clustering"],
      "XGBoost är en optimerad implementation av gradient boosting."),

    # ==================== GRID SEARCH / IMPORTANCE ====================
    q("Hyperparametrar", "Lätt",
      "Vad innebär Grid Search?",
      "Att systematiskt testa fördefinierade kombinationer av hyperparametrar.",
      ["Att slumpmässigt ta bort features.",
       "Att skapa labels.",
       "Att alltid träna ett neuralt nätverk."],
      "Grid Search går igenom ett rutnät av parameterkombinationer."),

    q("Hyperparametrar", "Medel",
      "Varför kombineras Grid Search ofta med cross-validation?",
      "För att jämföra hyperparameterkombinationer med en mer robust uppskattning av generalisering.",
      ["För att göra target kontinuerlig.",
       "För att skapa fler datapunkter.",
       "För att göra modellen unsupervised."],
      "Cross-validation minskar beroendet av en enda validation-split."),

    q("Hyperparametrar", "Medel",
      "Vilken är en vanlig nackdel med Grid Search?",
      "Det kan bli mycket beräkningskrävande.",
      ["Det kan inte användas med supervised learning.",
       "Det testar aldrig hyperparametrar.",
       "Det kräver alltid bilddata."],
      "Antalet kombinationer växer snabbt när fler parametrar och värden läggs till."),

    q("Hyperparametrar", "Svår",
      "Vad är en möjlig fördel med Randomized Search jämfört med Grid Search?",
      "Den kan utforska ett större parameterutrymme med en begränsad beräkningsbudget.",
      ["Den garanterar alltid den globala optimumlösningen.",
       "Den behöver ingen modell.",
       "Den fungerar bara för PCA."],
      "Randomized Search testar slumpmässiga kombinationer och kan vara effektivare i stora sökutrymmen."),

    q("Feature importance", "Lätt",
      "Vad gör permutation importance i princip?",
      "Blandar en features värden och mäter hur mycket modellens prestanda försämras.",
      ["Raderar target.", "Tränar alltid en CNN.", "Mäter endast korrelation mellan features."],
      "En viktig feature ger ofta tydlig prestandaförsämring när dess information förstörs."),

    q("Feature importance", "Medel",
      "Vad mäter trädmodellens inbyggda feature importance ofta?",
      "Hur mycket en feature bidrar till förbättringar i trädens splits enligt modellens kriterium.",
      ["Hur stor kausal effekt featuren har.",
       "Hur ofta featuren är saknad.",
       "Hur många unika värden target har."],
      "Impurity- eller gain-baserad importance bygger på hur splits förbättrar trädens mål."),

    q("Feature importance", "Svår",
      "Varför ska feature importance inte automatiskt tolkas som kausalitet?",
      "En feature kan vara prediktiv utan att orsaka utfallet.",
      ["Alla prediktiva features är per definition kausala.",
       "Kausalitet kan alltid avläsas direkt från Random Forest.",
       "Permutation importance fungerar bara vid experiment."],
      "Prediktion och orsakssamband är olika frågor."),

    q("Feature importance", "Svår",
      "Vad kan hända med permutation importance när två features är starkt korrelerade och bär liknande information?",
      "Betydelsen för var och en kan underskattas eftersom den andra fortfarande bär liknande information.",
      ["Båda får alltid maximal importance.",
       "Modellen kan inte tränas.",
       "Accuracy blir alltid noll."],
      "Korreklerade features kan ersätta varandra, vilket påverkar hur importance fördelas."),

    # ==================== REINFORCEMENT LEARNING ====================
    q("Reinforcement Learning", "Lätt",
      "Vad kännetecknar Reinforcement Learning?",
      "En agent lär sig genom handlingar och belöningar i en miljö.",
      ["Modellen får ett facit för varje rad.",
       "Metoden används bara för regression.",
       "Det finns ingen interaktion med en miljö."],
      "Agenten försöker maximera långsiktig belöning."),

    q("Reinforcement Learning", "Medel",
      "Vad är en policy i Reinforcement Learning?",
      "En strategi som anger vilken handling agenten väljer i olika tillstånd.",
      ["Ett statistiskt signifikanstest.", "En train/test-split.", "En PCA-komponent."],
      "Policyn beskriver agentens beslutsregel."),

    q("Reinforcement Learning", "Medel",
      "Vad är exploration vs exploitation?",
      "Balansen mellan att prova nya handlingar och att välja sådant som redan verkar ge hög belöning.",
      ["Balansen mellan train och test.",
       "Balansen mellan precision och recall.",
       "Skillnaden mellan PCA och t-SNE."],
      "RL-agenter behöver ofta utforska för att upptäcka bättre strategier."),

    q("Reinforcement Learning", "Svår",
      "Vad skiljer främst Reinforcement Learning från klassisk supervised learning?",
      "RL lär från konsekvenser och belöningar över sekvenser av handlingar snarare än facit för varje enskilt exempel.",
      ["RL använder aldrig data.", "Supervised learning har ingen target.", "Det finns ingen skillnad."],
      "I RL kan belöningen vara fördröjd och agentens handlingar påverkar framtida data."),

    # ==================== ANN / CNN ====================
    q("Neurala nätverk", "Lätt",
      "Vad står ANN för?",
      "Artificial Neural Network",
      ["Automated Numerical Node", "Adaptive Normal Network", "Artificial Nearest Neighbor"],
      "ANN är den generella termen Artificial Neural Network."),

    q("Neurala nätverk", "Lätt",
      "Vad är en viktig skillnad mellan ett vanligt fullt kopplat ANN och ett CNN?",
      "CNN använder convolution-lager som utnyttjar lokal struktur i exempelvis bilder.",
      ["ANN kan aldrig användas för klassificering.",
       "CNN saknar vikter.",
       "ANN är alltid unsupervised."],
      "CNN är särskilt bra på strukturerad grid-data som bilder."),

    q("Neurala nätverk", "Medel",
      "Varför är CNN särskilt effektivt för bilddata?",
      "Samma filter kan upptäcka lokala mönster på olika positioner i bilden.",
      ["Varje pixel kräver en helt separat modell.",
       "CNN behöver inga träningsdata.",
       "CNN gör alltid dimensionsreduktion till exakt två dimensioner."],
      "Weight sharing och lokala receptive fields gör CNN effektivt för bildstruktur."),

    q("Neurala nätverk", "Lätt",
      "Vad är en aktiveringsfunktion?",
      "En funktion som omvandlar en neurons signal och ofta introducerar icke-linjäritet.",
      ["Ett sätt att läsa CSV-filer.", "En klustringsalgoritm.", "En Kafka-topic."],
      "Aktiveringsfunktioner gör att nätverk kan lära komplexa icke-linjära samband."),

    q("Neurala nätverk", "Medel",
      "Vilken aktiveringsfunktion är mycket vanlig i dolda lager?",
      "ReLU",
      ["Kaplan-Meier", "K-means", "Grid Search"],
      "ReLU(x) = max(0, x) är vanlig tack vare enkelhet och bra optimeringsegenskaper."),

    q("Neurala nätverk", "Medel",
      "Vilken aktiveringsfunktion används ofta i outputlagret för binär klassificering?",
      "Sigmoid",
      ["ReLU alltid", "PCA", "DBSCAN"],
      "Sigmoid ger ett värde mellan 0 och 1 som kan tolkas som sannolikhetsliknande output."),

    q("Neurala nätverk", "Svår",
      "Vilken aktiveringsfunktion används ofta i outputlagret för flerkklassklassificering med ömsesidigt uteslutande klasser?",
      "Softmax",
      ["Linear", "K-means", "Spearman"],
      "Softmax omvandlar logits till en sannolikhetsfördelning över klasser."),

    q("Neurala nätverk", "Svår",
      "Varför behövs icke-linjära aktiveringsfunktioner i djupa nätverk?",
      "Utan dem skulle flera linjära lager tillsammans fortfarande motsvara en linjär transformation.",
      ["För att göra datasetet större.",
       "För att ersätta loss-funktionen.",
       "För att skapa testdata."],
      "Icke-linjäritet gör att nätverket kan representera komplexa funktioner."),

    # ==================== KAFKA / STREAMING ====================
    q("Kafka & Streaming", "Lätt",
      "Vad används Apache Kafka främst till?",
      "Distribuerad hantering av event- och dataströmmar.",
      ["Bildklassificering", "PCA", "Hypotesprövning"],
      "Kafka är en plattform för event streaming och meddelandeflöden."),

    q("Kafka & Streaming", "Medel",
      "Varför kan Kafka vara bättre än enbart synkrona HTTP-anrop för stora kontinuerliga dataströmmar?",
      "Producenter och konsumenter kan frikopplas och meddelanden buffras och lagras.",
      ["HTTP kan aldrig skicka data.",
       "Kafka kräver ingen server.",
       "Kafka tränar automatiskt ML-modeller."],
      "Kafka gör det lättare att hantera asynkrona flöden, toppar och flera konsumenter."),

    q("Kafka & Streaming", "Medel",
      "Vad är en Kafka topic?",
      "En namngiven ström eller kategori där events publiceras.",
      ["En aktiveringsfunktion.", "En ML-hyperparameter.", "Ett statistiskt test."],
      "Producenter skriver events till topics och konsumenter läser från dem."),

    q("Kafka & Streaming", "Medel",
      "Vad är en producer i Kafka?",
      "En komponent som publicerar meddelanden till Kafka.",
      ["En komponent som bara visualiserar data.",
       "En modell som gör regression.",
       "En PCA-komponent."],
      "Producers skickar events till topics."),

    q("Kafka & Streaming", "Medel",
      "Vad är en consumer i Kafka?",
      "En komponent som läser och bearbetar meddelanden från Kafka.",
      ["En komponent som alltid skapar topics.",
       "En algoritm för klustring.",
       "En aktiveringsfunktion."],
      "Consumers prenumererar på och bearbetar events."),

    q("Kafka & Streaming", "Svår",
      "Vad är en viktig fördel med Kafka-loggens persistens?",
      "Konsumenter kan läsa om tidigare events och bearbeta data i egen takt.",
      ["Alla events raderas omedelbart.",
       "Det gör systemet strikt synkront.",
       "Det förhindrar flera konsumenter."],
      "Kafka lagrar events enligt retention-regler och möjliggör replay."),

    q("Kafka & Streaming", "Svår",
      "Vad är en consumer group i Kafka?",
      "En grupp consumers som delar på arbetet med partitioner i en topic.",
      ["En samling ML-modeller.",
       "En databas för labels.",
       "En typ av HTTP-statuskod."],
      "Consumer groups gör det möjligt att skala konsumtion parallellt."),

    # ==================== BLANDADE SCENARIER ====================
    q("Scenario", "Svår",
      "Du har 500 features och vill först visualisera observationerna i två dimensioner. Vilket angreppssätt är rimligt?",
      "Standardisera vid behov och testa exempelvis PCA eller t-SNE för visualisering.",
      ["Använd accuracy direkt.",
       "Gör survival analysis utan target.",
       "Använd paired t-test på samtliga features."],
      "PCA och t-SNE är typiska verktyg för dimensionsreduktion och visualisering."),

    q("Scenario", "Svår",
      "En klassificeringsmodell har 98 % accuracy men bara 10 % recall för den sällsynta positiva klassen. Vad är den rimligaste tolkningen?",
      "Accuracy döljer sannolikt dålig prestanda på minoritetsklassen.",
      ["Modellen är perfekt.",
       "Recall spelar ingen roll när accuracy är hög.",
       "Problemet måste vara regression."],
      "Vid klassobalans kan accuracy vara hög trots att modellen missar nästan alla positiva fall."),

    q("Scenario", "Svår",
      "Du får 99 % accuracy på träning men 68 % på testdata. Vad misstänker du främst?",
      "Overfitting",
      ["Underfitting", "Perfekt generalisering", "Att problemet är unsupervised"],
      "Stor skillnad mellan train och test är ett klassiskt tecken på överanpassning."),

    q("Scenario", "Svår",
      "Du vill förutsäga om en patient återinskrivs inom 30 dagar. Vilken problemtyp är detta främst?",
      "Binär klassificering",
      ["Regression", "Klustring", "Dimensionsreduktion"],
      "Utfallet är ja/nej inom ett definierat tidsfönster."),

    q("Scenario", "Svår",
      "Du vill modellera exakt tid från utskrivning tills återinskrivning och vissa patienter återinskrivs aldrig under studien. Vilken metodfamilj är mest naturlig?",
      "Survival analysis",
      ["Vanlig K-means", "PCA", "Grid Search som enda modell"],
      "Här finns time-to-event och censurerade observationer."),

    q("Scenario", "Svår",
      "Du vill gruppera kunder efter köpbeteende men har inga fördefinierade kundsegment. Vilken metodtyp passar?",
      "Unsupervised clustering",
      ["Supervised klassificering med befintliga labels.",
       "Binär logistisk regression utan target.",
       "Survival analysis enbart."],
      "När labels saknas är klustring ett naturligt sätt att söka segment."),

    q("Scenario", "Svår",
      "Du vill upptäcka bedrägerier och det är mycket kostsamt att missa ett verkligt bedrägeri. Vilket klassificeringsmått bör få extra fokus?",
      "Recall för bedrägeriklassen",
      ["R-squared", "Silhouette score", "Explained variance från PCA"],
      "Hög recall minskar antalet falskt negativa bedrägerier."),

    q("Scenario", "Svår",
      "Du har flera miljoner events per minut från olika tjänster och flera system behöver konsumera samma data oberoende. Vad passar bäst?",
      "En distribuerad event streaming-plattform som Kafka",
      ["Endast ett synkront HTTP-anrop mellan varje par av system.",
       "PCA.",
       "Ett paired t-test."],
      "Kafka är byggt för hög genomströmning, frikoppling och flera oberoende konsumenter."),

    q("Scenario", "Svår",
      "Du vill optimera max_depth, learning_rate och n_estimators i XGBoost. Vad är dessa exempel på?",
      "Hyperparametrar",
      ["Targets", "Labels från testdata", "Aktiveringsfunktioner"],
      "Hyperparametrar väljs före eller under modelloptimering och lärs inte direkt som modellvikter."),

    q("Scenario", "Svår",
      "Din modell använder en feature som råkar innehålla information om utfallet efter den tidpunkt då prediktionen egentligen ska göras. Vad är detta?",
      "Dataläckage",
      ["Regularisering", "Bagging", "Censurering"],
      "Framtida eller otillåten information gör modellutvärderingen orealistiskt optimistisk."),

    q("Scenario", "Svår",
      "Du blandar en feature slumpmässigt och modellens accuracy faller från 0,90 till 0,61. Vad tyder det på?",
      "Modellen är starkt beroende av den featuren för sina prediktioner.",
      ["Featuren är helt irrelevant.",
       "Modellen har blivit unsupervised.",
       "Det bevisar att featuren orsakar target."],
      "Ett stort prestandafall vid permutation indikerar hög prediktiv betydelse, men inte nödvändigtvis kausalitet."),

    q("Scenario", "Svår",
      "Du har en bildklassificeringsuppgift med tusentals bilder. Vilken arkitektur är ofta ett naturligt första val?",
      "CNN",
      ["Kaplan-Meier", "K-means som enda klassificerare", "Cox regression"],
      "CNN utnyttjar lokal spatial struktur och vikt-delning i bilder."),
]

# Säkerställ att vi faktiskt har minst 90 frågor
assert len(QUESTIONS) >= 90, f"Frågebanken innehåller bara {len(QUESTIONS)} frågor."

DIFFICULTY_POINTS = {"Lätt": 1, "Medel": 2, "Svår": 3}

# ------------------------------------------------------------
# Statistikfil
# ------------------------------------------------------------
def default_stats():
    return {
        "total_answered": 0,
        "total_correct": 0,
        "sessions": 0,
        "question_stats": {},
        "category_stats": {},
        "wrong_history": [],
        "best_score_percent": 0.0,
        "last_session": None,
    }

def load_stats():
    if not os.path.exists(STATS_FILE):
        return default_stats()
    try:
        with open(STATS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default_stats()

def save_stats(stats):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

def question_id(question):
    return question["question"]

def update_stats(stats, question, is_correct):
    stats["total_answered"] += 1
    stats["total_correct"] += int(is_correct)

    qid = question_id(question)
    qstats = stats["question_stats"].setdefault(qid, {"seen": 0, "correct": 0, "wrong": 0})
    qstats["seen"] += 1
    qstats["correct"] += int(is_correct)
    qstats["wrong"] += int(not is_correct)

    cat = question["category"]
    cstats = stats["category_stats"].setdefault(cat, {"seen": 0, "correct": 0})
    cstats["seen"] += 1
    cstats["correct"] += int(is_correct)

    if not is_correct:
        stats["wrong_history"].append(qid)
        stats["wrong_history"] = stats["wrong_history"][-300:]

# ------------------------------------------------------------
# UI
# ------------------------------------------------------------
def clear():
    os.system("cls" if os.name == "nt" else "clear")

def header(title):
    print("=" * 72)
    print(title.center(72))
    print("=" * 72)

def ask_choice(prompt, valid):
    while True:
        value = input(prompt).strip().upper()
        if value in valid:
            return value
        print("Ogiltigt val. Försök igen.")

def menu_choice(prompt, low, high):
    while True:
        try:
            value = int(input(prompt).strip())
            if low <= value <= high:
                return value
        except ValueError:
            pass
        print(f"Ange ett heltal mellan {low} och {high}.")

# ------------------------------------------------------------
# Frågeurval
# ------------------------------------------------------------
def select_questions(mode, count, difficulty=None, category=None, stats=None):
    pool = QUESTIONS[:]

    if category:
        pool = [x for x in pool if x["category"] == category]

    if difficulty and difficulty != "Blandad":
        pool = [x for x in pool if x["difficulty"] == difficulty]

    if mode == "review":
        wrong_ids = set((stats or {}).get("wrong_history", []))
        review_pool = [x for x in pool if question_id(x) in wrong_ids]
        if review_pool:
            pool = review_pool
        else:
            print("\nIngen felhistorik ännu. Vanliga frågor används istället.")

    random.shuffle(pool)

    if count > len(pool):
        count = len(pool)

    return pool[:count]

# ------------------------------------------------------------
# En fråga
# ------------------------------------------------------------
def ask_question(question, number, total, training_mode=True, show_category=True):
    options = [question["correct"]] + question["wrong"]
    random.shuffle(options)

    letters = ["A", "B", "C", "D"]
    answer_map = dict(zip(letters, options))
    correct_letter = next(letter for letter, text in answer_map.items() if text == question["correct"])

    print("\n" + "-" * 72)
    meta = f"FRÅGA {number}/{total} | {question['difficulty']}"
    if show_category:
        meta += f" | {question['category']}"
    print(meta)
    print("-" * 72)
    print(question["question"])
    print()

    for letter in letters:
        print(f"{letter}) {answer_map[letter]}")

    start = time.time()
    user = ask_choice("\nDitt svar (A-D, eller X för att avbryta): ", {"A", "B", "C", "D", "X"})
    elapsed = time.time() - start

    if user == "X":
        return None

    is_correct = user == correct_letter

    if training_mode:
        if is_correct:
            print("\n✓ RÄTT")
        else:
            print(f"\n✗ FEL — rätt svar är {correct_letter}) {question['correct']}")
        print(f"\nFörklaring: {question['explanation']}")

    return {
        "correct": is_correct,
        "user_answer": user,
        "correct_answer": correct_letter,
        "seconds": elapsed,
        "question": question,
        "points": DIFFICULTY_POINTS[question["difficulty"]],
    }

# ------------------------------------------------------------
# Resultat
# ------------------------------------------------------------
def show_session_report(results, stats):
    if not results:
        print("\nInga frågor besvarades.")
        return

    correct = sum(r["correct"] for r in results)
    total = len(results)
    pct = 100 * correct / total

    earned_points = sum(r["points"] for r in results if r["correct"])
    max_points = sum(r["points"] for r in results)
    point_pct = 100 * earned_points / max_points if max_points else 0

    avg_time = sum(r["seconds"] for r in results) / total

    print("\n")
    header("RESULTAT")
    print(f"Rätt svar:          {correct}/{total} ({pct:.1f} %)")
    print(f"Viktade poäng:      {earned_points}/{max_points} ({point_pct:.1f} %)")
    print(f"Snittid per fråga:  {avg_time:.1f} sekunder")

    by_category = defaultdict(lambda: [0, 0])
    by_diff = defaultdict(lambda: [0, 0])

    for r in results:
        cat = r["question"]["category"]
        diff = r["question"]["difficulty"]
        by_category[cat][1] += 1
        by_diff[diff][1] += 1
        if r["correct"]:
            by_category[cat][0] += 1
            by_diff[diff][0] += 1

    print("\nResultat per område:")
    for cat, (c, n) in sorted(by_category.items()):
        print(f"  {cat:<28} {c:>2}/{n:<2}  ({100*c/n:5.1f} %)")

    print("\nResultat per svårighetsgrad:")
    for diff in ["Lätt", "Medel", "Svår"]:
        if diff in by_diff:
            c, n = by_diff[diff]
            print(f"  {diff:<8} {c:>2}/{n:<2}  ({100*c/n:5.1f} %)")

    wrong = [r for r in results if not r["correct"]]
    if wrong:
        print("\nOmråden att repetera:")
        weak = defaultdict(int)
        for r in wrong:
            weak[r["question"]["category"]] += 1
        for cat, n in sorted(weak.items(), key=lambda x: x[1], reverse=True):
            print(f"  - {cat}: {n} fel")

    stats["sessions"] += 1
    stats["best_score_percent"] = max(stats.get("best_score_percent", 0), pct)
    stats["last_session"] = datetime.now().isoformat(timespec="seconds")
    save_stats(stats)

# ------------------------------------------------------------
# Historisk statistik
# ------------------------------------------------------------
def show_stats(stats):
    clear()
    header("DIN STATISTIK")

    total = stats.get("total_answered", 0)
    correct = stats.get("total_correct", 0)

    if total == 0:
        print("\nIngen statistik ännu. Kör ett prov först.")
        input("\nTryck ENTER för att gå tillbaka...")
        return

    print(f"\nTotalt besvarade frågor: {total}")
    print(f"Totalt rätt:             {correct}")
    print(f"Total träffsäkerhet:     {100*correct/total:.1f} %")
    print(f"Antal sessioner:         {stats.get('sessions', 0)}")
    print(f"Bästa session:           {stats.get('best_score_percent', 0):.1f} %")

    print("\nPer kategori:")
    rows = []
    for cat, data in stats.get("category_stats", {}).items():
        seen = data["seen"]
        cor = data["correct"]
        rows.append((100*cor/seen if seen else 0, cat, cor, seen))

    for pct, cat, cor, seen in sorted(rows):
        marker = "⚠" if pct < 65 else "✓"
        print(f"  {marker} {cat:<28} {cor:>3}/{seen:<3} ({pct:5.1f} %)")

    qstats = stats.get("question_stats", {})
    hardest = []
    for question_text, data in qstats.items():
        if data["seen"] >= 2:
            rate = data["correct"] / data["seen"]
            hardest.append((rate, data["seen"], question_text))

    if hardest:
        print("\nFrågor du har haft svårast för:")
        for rate, seen, text in sorted(hardest)[:5]:
            print(f"  - {100*rate:5.1f}% rätt efter {seen} försök")
            print(f"    {text}")

    input("\nTryck ENTER för att gå tillbaka...")

# ------------------------------------------------------------
# Quiz-lägen
# ------------------------------------------------------------
def configure_and_run(stats, mode):
    clear()

    categories = sorted(set(x["category"] for x in QUESTIONS))

    if mode == "category":
        header("TRÄNA ETT OMRÅDE")
        for i, cat in enumerate(categories, 1):
            print(f"{i}) {cat}")
        idx = menu_choice("\nVälj område: ", 1, len(categories))
        category = categories[idx - 1]
    else:
        category = None

    print("\nSvårighetsgrad:")
    print("1) Blandad")
    print("2) Lätt")
    print("3) Medel")
    print("4) Svår")
    diff_map = {1: "Blandad", 2: "Lätt", 3: "Medel", 4: "Svår"}
    difficulty = diff_map[menu_choice("Välj: ", 1, 4)]

    max_possible = len([
        x for x in QUESTIONS
        if (not category or x["category"] == category)
        and (difficulty == "Blandad" or x["difficulty"] == difficulty)
    ])

    if mode == "review":
        wrong_ids = set(stats.get("wrong_history", []))
        review_count = len([
            x for x in QUESTIONS
            if question_id(x) in wrong_ids
            and (difficulty == "Blandad" or x["difficulty"] == difficulty)
        ])
        if review_count > 0:
            max_possible = review_count

    max_possible = max(1, max_possible)
    default_n = min(20, max_possible)

    print(f"\nDet finns upp till {max_possible} relevanta frågor.")
    count_raw = input(f"Antal frågor [{default_n}]: ").strip()
    if count_raw:
        try:
            count = max(1, min(int(count_raw), max_possible))
        except ValueError:
            count = default_n
    else:
        count = default_n

    training_mode = mode != "exam"

    selected = select_questions(
        mode=mode,
        count=count,
        difficulty=difficulty,
        category=category,
        stats=stats,
    )

    clear()
    if mode == "exam":
        header("PROVLÄGE")
        print("Ingen feedback visas förrän provet är klart.")
    elif mode == "review":
        header("REPETERA TIDIGARE FEL")
    else:
        header("TRÄNINGSLÄGE")

    print(f"\nAntal frågor: {len(selected)}")
    print(f"Svårighet: {difficulty}")
    if category:
        print(f"Område: {category}")
    input("\nTryck ENTER för att starta...")

    results = []

    for i, question in enumerate(selected, 1):
        result = ask_question(question, i, len(selected), training_mode=training_mode)
        if result is None:
            break

        results.append(result)
        update_stats(stats, question, result["correct"])
        save_stats(stats)

        if training_mode:
            input("\nTryck ENTER för nästa fråga...")

    if mode == "exam" and results:
        print("\n")
        header("FACIT")
        for i, r in enumerate(results, 1):
            symbol = "✓" if r["correct"] else "✗"
            print(f"\n{symbol} Fråga {i}: {r['question']['question']}")
            if not r["correct"]:
                print(f"   Rätt svar: {r['question']['correct']}")
            print(f"   {r['question']['explanation']}")

    show_session_report(results, stats)
    input("\nTryck ENTER för huvudmenyn...")

# ------------------------------------------------------------
# Adaptivt läge
# ------------------------------------------------------------
def adaptive_quiz(stats):
    clear()
    header("ADAPTIV TRÄNING")
    print("""
Du börjar på MEDel-nivå.
- Rätt svar ökar chansen för en svårare fråga.
- Fel svar gör att du får lättare eller relaterade frågor.
- Tidigare svaga områden prioriteras.
""")

    count_raw = input("Antal frågor [20]: ").strip()
    try:
        count = int(count_raw) if count_raw else 20
    except ValueError:
        count = 20
    count = max(5, min(count, 50))

    levels = ["Lätt", "Medel", "Svår"]
    level_idx = 1
    results = []
    used = set()

    input("\nTryck ENTER för att starta...")

    for i in range(1, count + 1):
        # Prioritera svaga kategorier från historiken
        category_scores = []
        for cat in sorted(set(x["category"] for x in QUESTIONS)):
            data = stats.get("category_stats", {}).get(cat, {"seen": 0, "correct": 0})
            if data["seen"] == 0:
                weakness = 0.55
            else:
                weakness = 1 - data["correct"] / data["seen"]
            category_scores.append((weakness + random.random() * 0.25, cat))

        category_scores.sort(reverse=True)
        preferred_categories = [x[1] for x in category_scores[:4]]

        candidates = [
            x for x in QUESTIONS
            if x["difficulty"] == levels[level_idx]
            and question_id(x) not in used
            and x["category"] in preferred_categories
        ]

        if not candidates:
            candidates = [
                x for x in QUESTIONS
                if x["difficulty"] == levels[level_idx]
                and question_id(x) not in used
            ]

        if not candidates:
            candidates = [x for x in QUESTIONS if question_id(x) not in used]

        if not candidates:
            break

        question = random.choice(candidates)
        used.add(question_id(question))

        result = ask_question(question, i, count, training_mode=True)
        if result is None:
            break

        results.append(result)
        update_stats(stats, question, result["correct"])
        save_stats(stats)

        if result["correct"] and level_idx < 2:
            level_idx += 1
        elif not result["correct"] and level_idx > 0:
            level_idx -= 1

        input("\nTryck ENTER för nästa fråga...")

    show_session_report(results, stats)
    input("\nTryck ENTER för huvudmenyn...")

# ------------------------------------------------------------
# Huvudprogram
# ------------------------------------------------------------
def main():
    stats = load_stats()

    while True:
        clear()
        header("STATISTIK & MACHINE LEARNING — TERMINALPROV")
        print(f"""
Frågebank: {len(QUESTIONS)} frågor

1) Träningsläge
2) Provläge
3) Repetera tidigare fel
4) Träna ett specifikt område
5) Adaptiv träning
6) Visa statistik
7) Nollställ statistik
0) Avsluta
""")

        choice = ask_choice("Välj: ", {"0", "1", "2", "3", "4", "5", "6", "7"})

        if choice == "0":
            print("\nLycka till med plugget!")
            break
        elif choice == "1":
            configure_and_run(stats, "training")
        elif choice == "2":
            configure_and_run(stats, "exam")
        elif choice == "3":
            configure_and_run(stats, "review")
        elif choice == "4":
            configure_and_run(stats, "category")
        elif choice == "5":
            adaptive_quiz(stats)
        elif choice == "6":
            show_stats(stats)
        elif choice == "7":
            confirm = ask_choice("Är du säker? (J/N): ", {"J", "N"})
            if confirm == "J":
                stats = default_stats()
                save_stats(stats)
                print("Statistiken är nollställd.")
                input("Tryck ENTER...")

if __name__ == "__main__":
    main()
