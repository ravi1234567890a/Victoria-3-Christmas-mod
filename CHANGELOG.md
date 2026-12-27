# Changelog

All notable changes to Merry Christmas, Austin!, newest first. The latest version is also in the README.

## 6.8
- **Pacing:** the far north's own Christmas now takes the festive slot on day 3 instead of a pop-up of its own, and the second festive event on day 15 sits out a year with a storyline event, so the busiest week of December has up to two fewer pop-ups.
- **New:** a one-line summary at the top of every option that costs or gives money, authority or legitimacy (157 options), with its Christmas Cheer, so the choices are easy to compare.
- **New:** the wish letter shows each wish's three stages, their deadlines and both Christmas Miracle endings when you point at it.
- **New:** **Austin remembers** earlier choices in his Christmas toast: your first Christmas gift, Baron Humbug's fate, your last granted wish, his friendship with the ruler, the road back and the Frost King.
- **New:** Baron Humbug **comes back stronger** after every win, with lower odds for you, bigger penalties, new showdown text and a growing offer to buy your Christmas. Beating him after two or more losses earns a comeback reward.
- **New:** **the world answers** your National Christmas Tree and Christmas Greetings: a neighbor copies your tree, or a friend writes back.
- **New:** **Austin's Christmas Album**, a journal entry that collects the festivities, festivals, toasts, decorations, endings and dedications each campaign has seen.
- **New:** **the Epilogue** to the Legend of Austin Tang, which adds up your campaign and ends with a choice of Austin Tang Day or the Austin Tang Schools. It uses Austin's in-game portrait; the mod adds no new art.
- **New:** **a year summary** on New Year's Eve: Cheer level, the economy, wishes granted, decorations, Baron Humbug and Austin's current story, on one screen.
- **Fixed:** *Every Wish Come True* now needs all 11 wishes, as its name says.

## 6.7
- **Fixed:** Christmas Cheer is capped at 400. The levels at 25, 75, 150 and 300 work as before.
- **Fixed:** the Cheer decisions can no longer be repeated for steady Cheer. The party can be thrown once every 3 years and the workshops funded once every 5, and the party, workshops, greetings and tree each give Cheer only the first 5 times.
- **Fixed:** losing a war now reliably starts Austin's reaction and the Long Road Back. The game's war-goal hook runs for the winning country, so the mod now listens for every war goal and checks whether a player was on the losing side. The Giant-Slayer check was made safe in the same way.
- **Fixed:** a storyline that ended in an older save now gets its Chronicle the next December.
- **Balance:** buying out Baron Humbug still ends the rivalry and counts for the Legend, but it no longer gives the permanent *Baron Humbug Defeated* bonus and gives 5 Cheer instead of 20. Rallying the nation is the way to earn them.
- **Checked:** every strategic region the mod names (35 of them) is defined in the game's own files.

## 6.6
- **New:** **The Long Road Back**, a three-Christmas story after a lost war, with exiles from the lost provinces and an ending that depends on what you did since.
- **New:** a second villain, **Cornelius Frostwick, the Frost King**, in a four-Christmas arc for later campaigns, with four endings.
- **New:** **The Chronicle of Austin's Christmases**, an epilogue to each of Austin's storylines that reads back your wars, laws, economy and Humbug, with dedications your campaign has to earn.
- **New:** **The Lean Years**, the Christmas Ledger's band for three Christmases without real growth, and a reward when they end.
- **New:** cotton, timber and wine winter events, with shortages in a boom and gluts in a slump.
- **New:** four Winter of Discontent crises tied to specific laws: suffrage, labor and child-labor laws, censorship and serfdom.
- **New:** Christmas in the far north (the Polar Night, the frozen rivers), Christmas under another flag for subject nations, and Christmas in the territories you rule.
- **New:** an 11th wish, **A School in Every Village**, for literacy.
- **New:** three rival pushbacks that depend on whether your rival is a military, trading or colonial power, and a description in the rivalry journal entry for each decoration on your tree.
- **Counters:** the mod now counts the war goals you enforce and lose, for the Chronicle and the Long Road Back.

## 6.5
- **New:** a **Legend of Austin Tang** journal entry. From the first December it shows a progress bar and a done or to-do line for each of the three conditions: the Grand Vision, *A Christmas Miracle* and Baron Humbug.
- **New:** event art that fits the country. The ten videos the mod used most now switch to a matching Victoria 3 video when your capital is in Asia, the Middle East, Africa or Latin America, and some military and industry events change art with the era.
- **New:** nine more Christmas toasts from Austin, including ones for a Christmas Miracle, twenty Christmases together and a summer Christmas. The most common toasts now have two versions that take turns, so the same words don't come back two years running.
- **New:** every non-Christian festival has a second description with other customs of that faith (the Night of Power and Eid prayers, the menorah and dreidel, rangoli and Bandi Chhor Divas, the reunion dinner, kadomatsu and osechi, Kathina robes, the new-yam festival, Grandfather Frost and the Snow Maiden). The two take turns each December.
- **Fixed:** six of the tropical regions and one religion that 6.3 checked for don't exist in Victoria 3, so warm Christmases never fired for South India, West, Central and East Africa or Ethiopia. The checks now use the game's own names: Madras, Bombay, Bengal, Central India, Senegal, the Niger, the Congo, the Zanj coast, Ethiopia and the Nile basin.
- **Balance:** the permanent late-game bonuses stack less. With every system completed, the best possible permanent building throughput bonus falls from about +50% to about +37%, and influence from about +355 to about +300. A Christmas Miracle, the Legend, Ten Christmases on Top, the Wish-Granter and Every Wish Come True give less throughput or influence; their prestige is unchanged.
- **Project:** a LICENSE file (MIT) and a CHANGELOG.

## 6.4
- **New:** every line of the mod is translated into French, German, Spanish, Brazilian Portuguese, Polish, Russian, Turkish, Japanese, Korean and Simplified Chinese, including the 6.3 content. Austin's and Baron Humbug's names are written in each language's own script where it has one.
- **Checks:** `dev/validate.py` also checks that each translation keeps the English line's game codes.
- **Text:** the Highlights Only description now lists Austin's reactions to your ruler and wars.

## 6.3
- **New:** Christmas around the world: summer and warm Christmases for the Southern Hemisphere and the tropics, and a festival of your own faith every December for non-Christian nations.
- **New:** Austin reacts to you: a first meeting with every new ruler, a Christmas toast about your war record and economy, and a reaction when you lose a war.
- **New:** four more Christmas Rivalry pushbacks, and every pushback's cost now grows with the rival's strength.
- **Clearer:** wish journal entries show the concrete target, and the Baron Humbug events show your current chance of winning.
- **Fewer pop-ups:** the festive and economic December events share one slot, the cake and snowball fight take turns, and Christmas Through the Ages skips some years.

## 6.2
- **Fixed:** Austin's letter to Santa now draws its wishes one at a time from the wishes still left, so it always offers 3 different wishes, or every wish that is left when fewer than 3 are.
- **New:** `dev/validate.py`, a check you can run on the mod's files (see For modders).
- **Docs:** the README and mod description now say the mod is English-only.

## 6.1
- **Fixed:** Austin's name is now proper game text, so it shows correctly in every language and logs no errors.
- **Fixed:** journal entries now have the progress text the game looks for.
- **Fixed:** the railway crash of 1873 now opens the Big Freeze panic event, so you get to respond to it.
- **Fixed:** Austin's letter to Santa no longer talks about Christmas candles when it arrives in January.
- **Balance:** wish goals that compounded too steeply (trade, army, navy, standard of living, friendships, buildings) are gentler at stages 2 and 3, and permanent production bonuses from wishes, rival decorations, the Star and the Austin Doctrine are smaller, so they can't stack into an overpowered late game.
- **Polish:** repeated flavor lines replaced.

## 6.0
- **New:** Austin's Letter to Santa (10 Christmas Wishes, 30 journal entries), the Christmas Rivalry, the Winter Economy, the Winter of Discontent and Christmases That Changed History.

## 5.0
- **Fixed:** the middle chapter of every Grand Vision storyline (Industrial Exhibition, Christmas Assembly, Envoys) was being skipped. Each storyline now really takes three Decembers.
- **Fixed:** three modifiers used a war-exhaustion stat that Victoria 3 no longer has; they now use War Support from Casualties.
- **Fixed:** Austin's portrait went blank if he died. He is now immortal, including in saves from older versions.
- **Fixed:** appointing Austin late in the year could fire two storyline stages in the same winter.
- **Fixed:** Christmas Cheer tiers can no longer step backwards after a big jump.
- **Updated for 1.15:** December is detected with the game's own month trigger, the on-actions follow the game's merge rules, the AI never takes the player-only decisions, and script files are saved with the encoding the game expects.
- **New:** the Christmas Ledger, Giant-Slayer, The Underdog's Christmas, A Christmas Hamper, Christmas Goodwill for Reform, and three earned storyline endings.
