# Presentation script

Exact words for each speaker, slide by slide. The same text is in each slide's speaker notes in the deck.
Total speaking time is about 18 minutes, including a 3-minute live demo.

| Speaker | Slides | Time |
|---|---|---|
| Madhav | 1, 2, 3, 4, 7, 9, 15, 25 | about 4.4 min |
| Shloka | 2, 6, 8, 13, 15, 24 | about 3.2 min |
| Shivam | 2, 10, 15, 16, 17, 19, 22 | about 3.6 min |
| Tanisha | 2, 11, 14, 15, 18, 23 | about 3.7 min |
| Saanvi | 2, 5, 12, 15, 20, 21 | about 3.2 min |

## Madhav

### Slide 1: Cover (about 20 s)

> Hi everyone. Our project asks one question: did rich countries really cut their emissions? We built a desktop tool with five linked views that compares two ways of counting a country's CO2, for 223 countries from 1990 to 2022. First, the five of us.

### Slide 2: The team (shared, your lines only)

> I'm Madhav. I built View B, the wealth-versus-emissions bubble chart, and the shared selection model that links all five views.
>
> Let's start with the claim we tested.

*Do:* Each person says only their own line, in card order, left to right.

### Slide 3: The headline (about 40 s)

> You've probably heard that rich countries have decoupled: their economies keep growing while their emissions fall. The UK is the textbook case. Since 1990 its GDP grew by 74 percent, and the CO2 it emits at home fell by 48 percent. That looks like proof that climate policy works. But look at the last line: official statistics only count CO2 emitted inside a country's borders.

### Slide 4: Two ways to count (about 45 s)

> So there are two ways to count. Territorial CO2 is what is emitted inside the borders. That's what official targets use. Consumption-based CO2 takes that, subtracts the CO2 in exports, and adds the CO2 in imports. Take a laptop made in China and sold in the UK. On the territorial measure its emissions count for China; on the consumption measure they count for the UK. So our central question is: did rich countries really cut their emissions, or partly move them abroad? Saanvi will explain our data.

### Slide 7: Linked views (about 40 s)

> This is the whole app. At the top is one control bar: the year with a play button, the choice between the two measures, a continent filter, and reset. When you click or brush countries in the map, the bubble chart or the scatter, that sets one shared list of selected countries, and every view redraws from it. The views never talk to each other; they only listen to that shared selection. That's what let the five of us build our views at the same time.

*If asked:* How does linking work in code? Every view has draw(df), called once, and update_view(state), called on every change, and all of them listen to one SelectionModel.

### Slide 9: View B: wealth vs emissions (about 40 s)

> View B plots wealth against emissions: GDP per person across, CO2 per person up, both on log scales. Bubble size is population, and colour is the continent, using a colour-blind-safe palette. Press play and the bubbles move through the years. You can drag a box to select countries, and each selected country draws a trail since 1990. You can see China climbing with its wealth, while the UK and Sweden move right and down.

### Slide 15: Live demo (shared, your lines only)

> Now a live demo. I'll drive, and each of us will explain our own view. Three questions.
>
*[Switch the basis to consumption.]*

> Second question: who imports emissions? In the bubble chart, I drag a box around the rich countries.
>
> Third question: how was a cut achieved? With the UK selected, I press play, and all five views step through the years together.

*Do:* Madhav drives the mouse. Open the app before the talk (it takes a few seconds to load). Start with Reset. Brush box in B: roughly 35k to 90k dollars, 4 to 12 tonnes. If anything breaks, go to the next slide and play the video.

### Slide 25: Questions (about 20 s)

> So, did rich countries really cut their emissions? Many did, especially in Europe, but part of the cut was moved abroad, and for some, like the United States, the cut disappears once imports count. Our code, report and demo video are on GitHub. Thank you! We're happy to take questions; each of us can answer for our own view.

*Do:* Questions about a view go to its owner (see the table).

*If asked:* Why 1990? It's the first year with consumption data. Why 10 percent? To exclude stagnant economies. How reliable are consumption estimates? They're modelled from trade data, so small economies such as Malta can swing implausibly; we flag them.

## Shloka

### Slide 2: The team (shared, your lines only)

> I'm Shloka. I built View A, the world map, and the map geometry that matches country shapes to the data.

*Do:* Each person says only their own line, in card order, left to right.

### Slide 6: Five questions (about 40 s)

> From that data we asked five questions. One: which countries grew richer while cutting emissions, and does that still hold once imports count? Two: which countries import emissions, and since when? Three: do emissions per person keep rising as countries get richer? Four: when a country cut emissions, which fuel fell, and what replaced it? And five: where are emissions concentrated? Each question has one main view, shown on the right, but all five views share one selection. Madhav will show how that works.

### Slide 8: View A: world map (about 40 s)

> View A is the world map. The colour shows the metric you pick: total, per person, per GDP, net imported, or cumulative CO2. Amounts span five orders of magnitude, so we use a sequential colour scale on a log axis. Net imports can be positive or negative, so that metric uses a diverging scale centred on zero. Countries with no data are hatched grey, so missing never looks like low. You click a country to select it, and hover for its numbers.

*If asked:* Why is the slider smooth? The shapes are drawn once and only recoloured each frame.

### Slide 13: Colour (about 40 s)

> We used one colour system with one rule: a colour means the same thing in every view. Continents use the Okabe-Ito palette, which is safe for colour-blind viewers. Amounts use a sequential scale: light for little, dark for a lot. Net imports use a diverging scale centred on zero. And the measures are fixed: black is GDP, orange is territorial, blue is consumption, green is decoupled, and grey always means not selected or no data. Colours that must be told apart also differ in lightness, so they still work in greyscale.

### Slide 15: Live demo (shared, your lines only)

> First question: is the UK's cut real? I click the UK on the map, and it's selected in every view at once.
>
> On the map, I switch the metric to net imported CO2. Net importers are red, and net exporters like China, India and Russia are blue.

### Slide 24: Next steps (about 35 s)

> Where would we take this next? First, trade partners: we can show how much CO2 a country imports, but not where it was emitted. Bilateral trade data would let the map draw those flows. Second, let users move the goalposts: change the GDP threshold and the baseline year, and watch the decoupled list change. Third, include all greenhouse gases, not just CO2. And fourth, a web version, so anyone can explore it without installing Python.

## Shivam

### Slide 2: The team (shared, your lines only)

> I'm Shivam. I built View C, the decoupling chart, and the shared metrics: the 1990 index, the growth rates and the decoupling rule.

*Do:* Each person says only their own line, in card order, left to right.

### Slide 10: View C: decoupling (about 45 s)

> View C is the decoupling chart. For up to four countries, it puts GDP, territorial CO2 and consumption CO2 on one scale, where 1990 equals 100. The axis is logarithmic, so doubling and halving look equally far from 100. Green shading marks the years a country counts as decoupled, and that isn't judged by eye: a year is green only if GDP is at least 10 percent above 1990 and CO2 is below its 1990 level. When you switch the measure, the other one stays visible but faded, and the green shading moves. That gap is our whole argument in one click.

*If asked:* Why at least 10 percent GDP growth? To leave out economies that barely grew, where falling CO2 isn't decoupling.

### Slide 15: Live demo (shared, your lines only)

> In the decoupling chart, GDP in black grew about 74 percent since 1990, while territorial CO2 in orange fell by almost half. The green band marks the years the UK counts as decoupled.
>
> On the consumption basis, the green band shrinks: the UK was decoupled in only 14 years, not 27.

### Slide 16: Demo video (backup) (about 10 s)

*ONLY IF THE LIVE DEMO FAILED: "Our laptop is giving us trouble, so here's a recording of the same three scenarios." Then click 'Watch on Google Drive' and play it (2 min 31 s). IF THE DEMO WORKED: "The recording of this demo is linked in our README." Then move on.*


### Slide 17: Q1: decoupling (about 45 s)

> Now the answers. Question one: who grew richer while cutting CO2? We used the same rule as the chart: GDP at least 10 percent above 1990, and CO2 below its 1990 level. On the official, territorial measure, 37 countries pass. Once imports count, only 26 still do. Eleven countries drop out, including the US, Switzerland and Belgium. Even the UK's cut shrinks: minus 48 percent at home, but only minus 25 percent on a consumption basis. The 26 that pass both are almost all in Europe, plus Japan and Jamaica.

*If asked:* Out of how many? 117 countries have both measures. Aren't some cuts just collapse? Yes: for post-Soviet countries like Estonia or Russia, part of the fall is the early-1990s industrial collapse, not policy.

### Slide 19: Q3: wealth and emissions (about 45 s)

> Question three: do emissions keep rising as countries get richer? It depends how you look. A snapshot across countries says yes: about 1 tonne per person in countries earning 4 to 8 thousand dollars a head, but 7 to 10 tonnes at 32 to 64 thousand. But follow each rich country over time and emissions rose, levelled off, then fell: 34 of 36 rich countries are now more than 10 percent below their peak. The catch is timing: the median peak was 1998 on the territorial measure, but 2005 once trade counts. So the fall started later than the official numbers suggest.

*If asked:* Consumption basis count? 31 of 35 rich countries are more than 10 percent below their consumption peak.

### Slide 22: The surprise (about 35 s)

> Our biggest surprise was the United States. On the official measure its emissions fell by 1 percent since 1990, so it counts as decoupled. But on a consumption basis they rose by 10 percent. The cut only exists on paper, because the manufacturing moved abroad. In 1990 the US was a small net exporter of emissions; by 2022 it imported more than any other country. And as we saw, even the UK's real cut halves once imports count.

## Tanisha

### Slide 2: The team (shared, your lines only)

> I'm Tanisha. I built View D, the outsourced-emissions scatter, and the tooltip and highlight style that every view shares.

*Do:* Each person says only their own line, in card order, left to right.

### Slide 11: View D: outsourced emissions (about 45 s)

> View D is the heart of the project. Each dot is a country: territorial CO2 per person across, consumption CO2 per person up. The diagonal is where the two are equal. A country above the line consumes more CO2 than it emits at home, so it's a net importer of emissions, like the UK or Sweden. Below the line are net exporters, like China. You can drag a box to select countries and hover for details, and when nothing is selected we label the five largest emitters. I also built the shared tooltip that every view uses.

### Slide 14: What failed and changed (about 45 s)

> Some things didn't go to plan. First, speed: redrawing all five views took about 325 milliseconds, over our 250 millisecond budget per animation frame. We fixed it by redrawing only the parts that move. Second, our testing session caught a real bug: clicking England selected the Netherlands. The map picked the nearest shape, so now it prefers the shape that actually contains the click. Third, about 100 countries have no consumption estimate, so they're shown in grey. Compared with the proposal, we added one shared data pipeline, one shared tooltip, and a strict numeric rule for decoupling instead of judging by eye.

*If asked:* How did you make it faster? Matplotlib blitting: we cache everything that doesn't move and redraw only what does, then do one full redraw when play stops.

### Slide 15: Live demo (shared, your lines only)

> And in the outsourcing scatter, the UK sits above the diagonal: it consumes more CO2 than it emits at home.
>
> In the scatter, the same countries light up, and almost all of them are above the diagonal: net importers. If I hover the United States, the tooltip shows both measures, GDP per person and population.

### Slide 18: Q2: who imports emissions (about 40 s)

> Question two: who imports emissions, and since when? In 1990, 73 countries were net importers of emissions. By 2022 it was 92, out of about 120 with both measures. 23 countries switched from exporter to importer, and only 8 went the other way. The biggest switch is the United States: from a small net exporter, minus 80 megatonnes, to the largest net importer in the world, plus 505. China is the mirror image: 1,284 megatonnes of its CO2 serves other countries' consumption.

*If asked:* Other big importers in 2022? UK 189, Japan 173, Germany 169 megatonnes. Big exporters? China 1,284, India 480, Russia 395.

### Slide 23: Challenges (about 40 s)

> Our main challenges. First, performance: five Matplotlib canvases animating together were too slow until we redrew only what moves. Second, joining three datasets: OWID mixes countries with groups like 'High-income', and map codes don't always match OWID's. Third, missing data: consumption estimates exist for only about 120 countries, so every view has to show what's missing. Fourth, defining decoupling: any threshold is a judgement call, and a 1990 baseline flatters post-Soviet economies whose industry collapsed in the early nineties.

*If asked:* Working as five people? The shared contract, draw once and update on every change, meant no view ever depended on another.

## Saanvi

### Slide 2: The team (shared, your lines only)

> I'm Saanvi. I built View E, the fuel and electricity mix, and the data pipeline that cleans and joins our three datasets.

*Do:* Each person says only their own line, in card order, left to right.

### Slide 5: Dataset (about 45 s)

> We use three open datasets. Our World in Data gives both CO2 measures, CO2 by fuel, GDP and population. Its energy file gives the electricity mix, and Natural Earth gives the country borders. Our pipeline drops 36 aggregate rows like 'Asia' and 'High-income', and keeps 1990 to 2022, because consumption data starts in 1990 and GDP ends in 2022. It joins everything to the map by country code, and adds per-person values, net imports and the 1990 index. That gives 223 countries plus the world. The biggest gap: only about 120 countries have consumption estimates, so we always show the others in grey instead of silently dropping them.

### Slide 12: View E: fuel mix (about 40 s)

> View E shows how a cut happened. The stacked areas are CO2 by fuel: coal, oil, gas, cement and flaring. The black line, on the right axis, is the share of electricity from low-carbon sources. This is the UK: coal almost disappears after 2012, while low-carbon electricity rises from about 22 to 56 percent. With nothing selected, the view shows the whole world.

### Slide 15: Live demo (shared, your lines only)

> In the fuel mix, coal almost disappears after 2012, while low-carbon electricity climbs from 22 to 56 percent. That's how the UK achieved a real cut.

### Slide 20: Q4: fuel mix (about 40 s)

> Question four: what fell, and what replaced it? We looked at the 26 countries that decoupled on both measures. Between 1990 and 2022 their coal CO2 fell by 49 percent and oil by 37 percent, but gas rose by 11 percent. So part of the cut was switching from coal to gas, not leaving fossil fuels. Meanwhile, the median share of low-carbon electricity rose from 32 to 62 percent. In the UK it went from 22 to 56 percent.

*If asked:* Biggest example? Denmark: low-carbon electricity went from 3 to 81 percent. Sweden and France were already above 85 percent in 1990.

### Slide 21: Q5: concentration (about 40 s)

> Question five: where are emissions concentrated? In very few places. Five countries, China, the US, India, Russia and Japan, produced 61 percent of all CO2 in 2022. History flips the ranking: since 1750 the US has emitted 25 percent of all CO2 ever, and China 15 percent. And per person, oil and gas producers lead: Qatar emits about 36 tonnes per person, against about 4.5 tonnes worldwide.

*If asked:* Does the map show the since-1750 numbers? No: the map's cumulative metric counts from 1990. The 25 and 15 percent count from 1750.

