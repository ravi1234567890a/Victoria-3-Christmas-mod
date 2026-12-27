"""Christmas around the world, and Austin's own reactions.

* Region-aware weather: countries whose capital is in the Southern Hemisphere get
  a summer Christmas, and tropical countries a warm one, so they are spared the
  blizzards and snowball fights and get events of their own.
* Faith-aware festivals: a country whose state religion is not Christian keeps
  Austin's December season, but each December it also celebrates its own great
  festival with him: Eid, Hanukkah, Diwali, the Lunar New Year, Shogatsu, the
  Festival of Lights on the Water, the Ancestors' Feast or a secular New Year.
* Austin reacts to the player: a new ruler, the nation's war record and its
  place in the world each get a word from him every December.
"""
import re
from mcalib import Module

m = Module("mca_world", "mca_world")

# ------------------------------------------------------------------ where and what we celebrate
SUMMER = ["region_brazil", "region_la_plata", "region_andes", "region_southern_africa", "region_oceania"]
# Strategic region names as Victoria 3 1.15 spells them (checked against the game files).
TROPICAL = ["region_indochina", "region_indonesia", "region_madras", "region_bombay", "region_bengal",
            "region_central_india", "region_central_america", "region_gran_colombia", "region_senegal",
            "region_niger", "region_congo", "region_zanj", "region_ethiopia", "region_nile_basin"]
# Where the capital is, for choosing event art that fits the country.
ART_REGIONS = {
    "asia": ["region_madras", "region_bombay", "region_bengal", "region_central_india", "region_punjab",
             "region_himalayas", "region_japan", "region_north_china", "region_south_china", "region_manchuria",
             "region_indochina", "region_indonesia"],
    "middle_east": ["region_persia", "region_anatolia", "region_north_africa", "region_central_asia"],
    "africa": ["region_senegal", "region_niger", "region_congo", "region_zanj", "region_ethiopia",
               "region_nile_basin", "region_southern_africa"],
    "latin_america": ["region_mexico", "region_central_america", "region_gran_colombia", "region_andes",
                      "region_brazil", "region_la_plata"],
}


def in_regions(regions):
    return "exists = capital\ncapital = {\n\tOR = {\n" + "".join(f"\t\tregion = sr:{r}\n" for r in regions) + "\t}\n}"


m.triggers.append("# Capital in the Southern Hemisphere: Christmas falls in high summer.\nmca_summer_christmas = {\n"
                  + "\n".join("\t" + l for l in in_regions(SUMMER).split("\n")) + "\n}\n")
m.triggers.append("# Capital in the tropics: no snow at Christmas, just the warm dry season.\nmca_tropical_christmas = {\n"
                  + "\n".join("\t" + l for l in in_regions(TROPICAL).split("\n")) + "\n}\n")
m.triggers.append("""# No snow at Christmas: summer in the south or warm in the tropics.
mca_warm_christmas = {
	OR = {
		mca_summer_christmas = yes
		mca_tropical_christmas = yes
	}
}
""")

for key, regions in ART_REGIONS.items():
    m.triggers.append(f"# Capital in {key.replace('_', ' ')}: used to pick event art that fits the country.\nmca_art_{key} = {{\n"
                      + "\n".join("\t" + l for l in in_regions(regions).split("\n")) + "\n}\n")

FAITHS = [
    ("christian", ["catholic", "protestant", "orthodox", "oriental_orthodox"]),
    ("islamic", ["sunni", "shiite"]),
    ("jewish", ["jewish"]),
    ("dharmic", ["hindu", "sikh"]),
    ("lunar", ["confucian", "mahayana", "gelugpa"]),
    ("shinto", ["shinto"]),
    ("theravada", ["theravada"]),
    ("animist", ["animist"]),
    ("secular", ["atheist"]),
]
for key, rels in FAITHS:
    body = "".join(f"\t\tcountry_has_state_religion = rel:{r}\n" for r in rels)
    m.triggers.append(f"mca_faith_{key} = {{\n\tOR = {{\n{body}\t}}\n}}\n")

# Whole sentences chosen by where the capital is and what the nation believes,
# used inside the December opening event.
m.customloc.append("""mca_scene = {
	type = country
	text = {
		trigger = { mca_summer_christmas = yes }
		localization_key = mca_scene_summer
	}
	text = {
		trigger = { mca_tropical_christmas = yes }
		localization_key = mca_scene_tropical
	}
	text = {
		localization_key = mca_scene_snow
		fallback = yes
	}
}

mca_faith_note = {
	type = country
	text = {
		trigger = { mca_faith_christian = yes }
		localization_key = mca_faith_note_christian
	}
	text = {
		localization_key = mca_faith_note_other
		fallback = yes
	}
}
""")
m.L("mca_scene_snow", "Snow is falling over the capital.")
m.L("mca_scene_summer", "It is high summer in the capital, the beaches are crowded with picnickers, and the Christmas puddings are melting in the shop windows.")
m.L("mca_scene_tropical", "The warm dry season has come to the capital, and the evenings smell of jasmine, woodsmoke and spiced cake.")
m.L("mca_faith_note_christian", " ")
m.L("mca_faith_note_other", " Christmas is not a festival of our nation's own faith, but Austin's season has become a national celebration all the same, and nobody wants to miss the party.")

# ------------------------------------------------------------------ the festivals
FEST = [
    dict(key="islamic", n=1, video="middleeast_islam", title="Austin and the Festival of Breaking the Fast",
         desc="Austin has learned that his December season means little to most of our people, who keep the fast of Ramadan and celebrate Eid al-Fitr when it ends. Rather than ask the nation to celebrate his festival, he has asked to celebrate theirs.\n\nHe proposes that the government honor Eid as the nation's own great festival of giving: alms for the poor, a public feast when the fast breaks, and lanterns in every street of [ROOT.GetCountry.GetName].",
         flavor="\"A feast is better when everyone is at the table.\"",
         opts=[("Fund the Eid alms for every poor household.", "mca_fest_islamic_alms", "The Eid Alms",
                "The government paid for the Eid alms, and no family went without a festival meal.",
                dict(state_standard_of_living_add=1)),
               ("Host a great feast at the palace when the fast breaks.", "mca_fest_islamic_feast", "The Palace Feast",
                "Austin broke the fast with the whole capital at the palace gates.",
                dict(country_legitimacy_base_add=8)),
               ("Hang lanterns in every street.", "mca_fest_islamic_lanterns", "The Festival Lanterns",
                "The lanterns of [ROOT.GetCountry.GetName] were admired by travelers from across the world.",
                dict(country_prestige_add=15))]),
    dict(key="jewish", n=2, video="europenorthamerica_judaism", title="Austin and the Festival of Lights",
         desc="Austin has noticed that while the rest of the world hangs wreaths, the people of [ROOT.GetCountry.GetName] light the candles of Hanukkah, one more each night for eight nights, to remember a temple rededicated against all odds.\n\nAustin, who has never met a stronger opponent he did not want to beat, says it is the best story he has ever heard. He wants the government to make the eight nights a national celebration.",
         flavor="\"Eight nights, and every one brighter than the last.\"",
         opts=[("Lights in every window of the capital.", "mca_fest_jewish_lights", "Eight Nights of Light",
                "Every window in the capital glowed for eight nights.",
                dict(country_prestige_add=10, country_legitimacy_base_add=5)),
               ("Coins and gifts for every child.", "mca_fest_jewish_gelt", "Coins for the Children",
                "Every child in the nation received festival coins and a gift.",
                dict(state_standard_of_living_add=0.75)),
               ("Rededicate the nation's schools and libraries.", "mca_fest_jewish_learning", "The Rededication",
                "In the spirit of the festival, the nation's schools and libraries were restored and reopened.",
                dict(country_tech_spread_mult=0.15))]),
    dict(key="dharmic", n=3, video="asia_hinduism_sikhism", title="Austin and Diwali",
         desc="The great festival of lamps has come to [ROOT.GetCountry.GetName]. Rows of little clay lamps line every roof and doorway, sweets are traded between neighbors, and the merchants have opened new account books for the new year. For the Sikhs it is also Bandi Chhor Divas, the day of release.\n\nAustin, a man who loves a fresh ledger more than most, has asked how the government should mark the festival.",
         flavor="\"Light conquers darkness, and a new ledger conquers last year's debts.\"",
         opts=[("Open new ledgers: lower the fees for every merchant.", "mca_fest_dharmic_ledgers", "The New Ledgers",
                "The new year began with lower fees and fresh account books for every merchant.",
                dict(building_throughput_add=0.02)),
               ("A lamp in every home, paid for by the treasury.", "mca_fest_dharmic_lamps", "A Lamp in Every Home",
                "No home in the nation stayed dark during the festival of lamps.",
                dict(country_legitimacy_base_add=8)),
               ("Fireworks over every city.", "mca_fest_dharmic_fireworks", "The Diwali Fireworks",
                "The fireworks of [ROOT.GetCountry.GetName] were the talk of the season.",
                dict(country_prestige_add=15))]),
    dict(key="lunar", n=4, video="asia_confucianism_shinto", title="Austin and the Lunar New Year",
         desc="In [ROOT.GetCountry.GetName] the great festival of the year is not Christmas but the Lunar New Year. Families travel across the country to be together, doors are painted with red couplets, children receive red envelopes, and by custom every debt should be settled before the year turns.\n\nAustin has started planning his New Year's celebrations in December, which everyone agrees is early, and asked what the government should do.",
         flavor="\"Settle your debts, sweep your floors, and let the firecrackers do the rest.\"",
         opts=[("Red envelopes for every family.", "mca_fest_lunar_envelopes", "Red Envelopes",
                "The government sent a red envelope to every poor family for the New Year.",
                dict(state_standard_of_living_add=0.75)),
               ("Settle the state's debts before the year turns.", "mca_fest_lunar_debts", "Debts Settled for the New Year",
                "The state paid its suppliers before the New Year, as custom asks, and business has never been better.",
                dict(building_throughput_add=0.02)),
               ("Dragon dances and firecrackers in the capital.", "mca_fest_lunar_dragons", "The Dragon Dance",
                "The New Year's dragon dance in the capital was the longest anyone had ever seen.",
                dict(country_prestige_add=15))]),
    dict(key="shinto", n=5, video="asia_confucianism_shinto", title="Austin and the New Year Festival",
         desc="The end of the year is the busiest season in [ROOT.GetCountry.GetName]. Every house is swept from top to bottom in the great year-end cleaning, rice cakes are pounded for the New Year, and at midnight the temple bells ring one hundred and eight times before families make their first visit of the year to the shrines.\n\nAustin, who arrived wearing a scarlet coat, has been told politely that the festival is celebrated in white and red. He has asked how he can help.",
         flavor="\"A clean house for a new year.\"",
         opts=[("A great year-end cleaning of every ministry.", "mca_fest_shinto_cleaning", "The Year-End Cleaning",
                "Every ministry was swept out for the New Year, along with a great many old files.",
                dict(country_bureaucracy_add=40)),
               ("Lead the nation's first shrine visit of the year.", "mca_fest_shinto_shrine", "The First Visit of the Year",
                "Austin joined the crowds at the shrines on New Year's morning.",
                dict(country_legitimacy_base_add=8)),
               ("Rice cakes for every household.", "mca_fest_shinto_mochi", "Rice Cakes for the New Year",
                "The government paid for New Year's rice cakes in every poor district.",
                dict(state_standard_of_living_add=0.75))]),
    dict(key="theravada", n=6, video="asia_buddhism", title="Austin and the Festival of Lights on the Water",
         desc="When the full moon rose at the end of the rainy season, the rivers and canals of [ROOT.GetCountry.GetName] filled with thousands of little floating lanterns made of banana leaves and flowers, each one carrying away a year's worries. In the monasteries, families have been making merit with gifts of robes and food for the monks.\n\nAustin floated a lantern of his own and has not stopped talking about it. He wants the government to make the festival even grander.",
         flavor="\"Let the river carry it away.\"",
         opts=[("Lanterns on every river in the country.", "mca_fest_theravada_lanterns", "Lanterns on the Water",
                "The rivers of [ROOT.GetCountry.GetName] glowed for a whole night.",
                dict(country_prestige_add=10, country_legitimacy_base_add=5)),
               ("Gifts of robes and food for every monastery.", "mca_fest_theravada_merit", "Merit for the Nation",
                "The government made merit on behalf of the whole nation, and the monasteries are grateful.",
                dict(country_legitimacy_base_add=8)),
               ("Royal boat races on the great river.", "mca_fest_theravada_boats", "The Royal Boat Races",
                "Crowds lined the riverbanks for the grandest boat races in living memory.",
                dict(country_prestige_add=15))]),
    dict(key="animist", n=7, video="africa_animism", title="Austin and the Feast of the Ancestors",
         desc="At the turning of the year, the people of [ROOT.GetCountry.GetName] honor their ancestors with feasts, music and offerings, and the elders tell the old stories late into the night.\n\nAustin has sat with the elders for three nights running and has asked for the stories to be written down. He wants the government to honor the feast properly this year.",
         flavor="\"We stand on the shoulders of those who came before.\"",
         opts=[("A great feast in every village.", "mca_fest_animist_feast", "The Feast of the Ancestors",
                "Every village held a feast for its ancestors, paid for by the government.",
                dict(state_standard_of_living_add=0.75)),
               ("Honor the elders with seats in the government.", "mca_fest_animist_elders", "The Council of Elders",
                "The elders were given an honored place in the nation's councils.",
                dict(country_legitimacy_base_add=8)),
               ("Drums and dancing in the capital for a week.", "mca_fest_animist_drums", "The Great Drum Festival",
                "The drums of the festival could be heard from one end of the capital to the other.",
                dict(country_prestige_add=15))]),
    dict(key="secular", n=8, video="europenorthamerica_london_center", title="Austin and the New Year Holiday",
         desc="The government of [ROOT.GetCountry.GetName] does not recognize any religious festival, but nobody has ever managed to stop people celebrating the end of the year. Fir trees have appeared in the squares under the name of New Year trees, and a jolly old man called Grandfather Frost is said to bring the presents.\n\nAustin says he is happy to celebrate under any name as long as there is cake. He has asked how the state should mark the holiday.",
         flavor="\"Call it what you like. Just pass the cake.\"",
         opts=[("New Year trees in every square.", "mca_fest_secular_trees", "The New Year Trees",
                "Every town square in the nation had its own New Year tree.",
                dict(country_prestige_add=10, country_legitimacy_base_add=5)),
               ("A paid holiday for every worker.", "mca_fest_secular_holiday", "The Workers' New Year",
                "Every worker was given the New Year holiday on full pay.",
                dict(state_standard_of_living_add=0.75)),
               ("A New Year exhibition of science and industry.", "mca_fest_secular_science", "The New Year Exhibition",
                "The New Year exhibition showed off the latest inventions to huge crowds.",
                dict(country_weekly_innovation_mult=0.1))]),
]
# A second description for each festival, with other customs of the same faith.
# The two take turns from one December to the next, so the festival never reads
# the same way twice running.
FEST_ALT = {'islamic': 'The last nights of Ramadan have come to [ROOT.GetCountry.GetName]. On the Night of Power the mosques stay full until dawn, and every evening the streets fill with families breaking the fast together over dates and water before the iftar meal. Tailors are working through the night on new clothes for Eid morning, when the whole nation goes to prayer and then visits its neighbors.\n\nAustin, who has kept the fast with the palace staff for a week and is very hungry, has asked how the government should mark the end of the month.', 'jewish': 'Hanukkah has come again to [ROOT.GetCountry.GetName]. The menorahs are lit in the windows facing the street, so that every passer-by can see the miracle of the oil, and the kitchens smell of potato pancakes and doughnuts fried in oil for the same reason. In every house the children are spinning dreidels for chocolate coins.\n\nAustin lost eleven coins at the dreidel last night to a seven-year-old, and wants a rematch. In the meantime he has asked how the state should keep the festival.', 'dharmic': "Diwali has come to [ROOT.GetCountry.GetName]. The doorsteps are bright with rangoli patterns of colored powder and flowers, families pray to Lakshmi for a prosperous year, and on the night of the new moon every lamp in the country is lit at once. In Amritsar the Golden Temple glows with lights for Bandi Chhor Divas, when the Sikhs remember Guru Hargobind's release from prison with fifty-two princes.\n\nAustin has spent the afternoon learning to draw a rangoli and has asked how the government can add to the celebrations.", 'lunar': "The Lunar New Year is coming to [ROOT.GetCountry.GetName]. On New Year's Eve every family gathers for the reunion dinner, with dumplings shaped like silver ingots and a whole fish that is never finished, so that there will be plenty left over in the year to come. Lion dancers go from shop to shop, and the celebrations will not end until the lanterns are lit on the fifteenth day.\n\nAustin has been invited to three reunion dinners on the same night and intends to attend all of them. He has asked what the government should do.", 'shinto': "The year is ending in [ROOT.GetCountry.GetName]. Pine and bamboo kadomatsu stand at every gate to welcome the gods of the new year, families are filling lacquer boxes with osechi, the New Year's food that keeps for days, and on New Year's Eve everyone eats long noodles for a long life while the temple bells ring out the old year's troubles.\n\nAustin, who has been warned not to sweep the house on New Year's Day or he will sweep away the luck, has asked how the government should mark the festival.", 'theravada': "It is the season of Kathina in [ROOT.GetCountry.GetName]. The monks have finished the three months of the rains retreat, and every village is carrying new robes to its monastery in a procession of drums and banners. Soon the full moon will rise and the rivers will fill with floating lanterns, each one carrying away a year's bad luck.\n\nAustin walked in the procession to the capital's oldest monastery and was given a seat of honor. He has asked how the government should support the festival.", 'animist': 'The harvest is in, and across [ROOT.GetCountry.GetName] the villages are holding the festival of the new yams, when nobody may eat the new crop until the ancestors have been offered the first of it. Masked dancers come out of the forest, the drums play for three days, and the elders pour libations for everyone who came before.\n\nAustin was handed a mask and asked to dance, which he did, badly but with great enthusiasm. He wants the government to honor the festival.', 'secular': "New Year is coming to [ROOT.GetCountry.GetName]. Grandfather Frost is said to be on his way with his granddaughter the Snow Maiden, ice sculptures are rising in the capital's parks, and the factories have promised every worker a tangerine and a box of sweets for the holiday. At midnight the whole country will raise a glass as the clock strikes twelve.\n\nAustin has volunteered to play Grandfather Frost at the children's party and has asked how the state should mark the holiday."}

for f in FEST:
    opts = []
    for text, mk, mname, mdesc, types in f["opts"]:
        m.mod(mk, mname, mdesc, "modifier_flag_positive.dds", **types)
        opts.append(dict(text=text, effect=f"add_modifier = {{ name = {mk} months = 12 }}\nmca_cheer_10 = yes"))
    m.event(f["n"], f["title"], "", f["flavor"], opts, f["video"], icon="event_default.dds",
            trigger=f"is_player = yes\nmca_faith_{f['key']} = yes", portrait=True,
            descs=[("has_variable = mca_fest_alt", FEST_ALT[f["key"]]), (None, f["desc"])], album=("event", "local"))

# Hidden: picks this December's festival for a country whose faith is not Christian.
m.event(9, "", "", "", [], "", hidden=True,
        trigger="is_player = yes\nNOT = { mca_faith_christian = yes }",
        immediate="if = { limit = { has_variable = mca_fest_alt } remove_variable = mca_fest_alt }\nelse = { set_variable = mca_fest_alt }\n" + "\n".join(
            f"{'if' if i == 0 else 'else_if'} = {{ limit = {{ mca_faith_{f['key']} = yes }} trigger_event = {{ id = mca_world.{f['n']} days = 5 popup = yes }} }}"
            for i, f in enumerate(FEST)))

# ------------------------------------------------------------------ warm-weather Christmas events
m.mod("mca_heatwave_shade", "Shade for the Season", "Austin's awnings and cold drinks kept the nation cheerful through the Christmas heatwave.",
      "modifier_flag_positive.dds", country_legitimacy_base_add=5, state_mortality_mult=-0.05)
m.mod("mca_heatwave_holiday", "A Holiday at the Seaside", "The whole nation took Christmas week off and went to the sea.",
      "modifier_flag_positive.dds", state_standard_of_living_add=0.5)
m.event(20, "The Christmas Heatwave",
        "It is the hottest Christmas week anyone in [ROOT.GetCountry.GetName] can remember. The chocolate in the shop windows has melted, the carolers are singing from the shade of the trees, and Santa's helpers in the department stores are fainting inside their fur-trimmed coats.\n\nAustin, who refuses to give up his scarlet coat, has asked the government to do something before the Christmas dinners spoil.",
        "\"I'm dreaming of a cool Christmas.\"",
        [dict(text="Awnings, ice and cold drinks in every square.", effect="add_modifier = { name = mca_heatwave_shade months = 6 }\nmca_cheer_10 = yes"),
         dict(text="Close the offices. Everyone to the seaside!", effect="add_modifier = { name = mca_heatwave_holiday months = 6 }\nmca_cheer_10 = yes")],
        "unspecific_ruler_speaking_to_people", icon="event_default.dds",
        trigger="is_player = yes\nmca_warm_christmas = yes", album=("event", "fest"))

m.mod("mca_water_fight_champion", "Water Fight Champions", "Austin led the nation to a soaking victory in the Great Christmas Water Fight.",
      "modifier_flag_positive.dds", country_prestige_add=10, unit_morale_recovery_mult=0.05)
m.mod("mca_beach_picnic", "The Christmas Picnic", "The whole capital ate its Christmas dinner on the beach.",
      "modifier_flag_positive.dds", state_standard_of_living_add=0.5)
m.event(21, "The Great Christmas Water Fight",
        "What began as a single bucket of water thrown by an overheated birthday guest has escalated into the largest summer battle in the history of [ROOT.GetCountry.GetName]. Ministers, generals and street children are armed with buckets, pumps and fire hoses, and a dripping messenger reports that Austin's side is winning.",
        "The only war everyone enjoys, even in summer.",
        [dict(text="Charge! Fight alongside Austin!", effect="add_modifier = { name = mca_water_fight_champion months = 12 }\nmca_cheer_10 = yes"),
         dict(text="Call a truce and take the whole capital to the beach for a picnic.", effect="add_modifier = { name = mca_beach_picnic months = 6 }\nmca_cheer_10 = yes")],
        "unspecific_military_parade", icon="event_default.dds",
        trigger="is_player = yes\nmca_warm_christmas = yes", album=("event", "fest"))

# ------------------------------------------------------------------ Austin meets the ruler
RULER = "[SCOPE.sCharacter('mca_ruler').GetFullName]"
m.mod("mca_austin_ruler_friends", "Austin's Friendship with the Ruler", "Austin and our ruler have become firm friends, and the whole government feels it.",
      "modifier_flag_positive.dds", country_legitimacy_base_add=5)
m.mod("mca_austin_ruler_advice", "Austin's Advice to the Ruler", "Austin has the ruler's ear on matters of the economy.",
      "modifier_coins_positive.dds", building_throughput_add=0.01)
m.mod("mca_austin_ruler_tension", "Austin Keeps His Distance", "Austin and our ruler are polite to each other in public. In private, less so.",
      "modifier_flag_positive.dds", country_authority_add=25)
m.event(30, "Austin Meets the Ruler",
        "", "\"Every ruler should have one friend who tells them the truth.\"",
        [dict(text="Austin offers his friendship.", effect="set_variable = { name = mca_ruler_choice value = 1 }\nadd_modifier = { name = mca_austin_ruler_friends months = 60 }\nmca_cheer_5 = yes"),
         dict(text="Austin offers advice on the economy.", effect="set_variable = { name = mca_ruler_choice value = 2 }\nadd_modifier = { name = mca_austin_ruler_advice months = 60 }"),
         dict(text="Austin keeps a respectful distance.", effect="set_variable = { name = mca_ruler_choice value = 3 }\nadd_modifier = { name = mca_austin_ruler_tension months = 36 }")],
        "unspecific_ruler_speaking_to_people", icon="event_election.dds", portrait=True,
        trigger="is_player = yes\nexists = ruler",
        immediate="ruler = { save_scope_as = mca_ruler }\nset_variable = { name = mca_last_ruler value = ruler }",
        descs=[
            ("ruler = { has_trait = trait_child }",
             f"The nation has a new ruler, {RULER}, who is still a child. At the Christmas reception the young ruler marched straight past the ministers to ask Austin whether it was true that he had met Santa.\n\nAustin said yes, of course, and has since been seen teaching the ruler how to read a budget. The regents are not sure what to make of it."),
            ("ruler = { OR = { has_trait = cruel has_trait = ruthless has_trait = wrathful } }",
             f"Our ruler, {RULER}, is not known for a gentle temper. When Austin was presented at court this Christmas, the room went quiet, and the ruler asked him, in front of everyone, what exactly a Minister of Christmas is for.\n\nAustin answered that he is for making the nation strong enough that its ruler never has to be cruel to anyone. Nobody is sure whether the ruler laughed."),
            ("ruler = { OR = { has_trait = honorable has_trait = tactful } }",
             f"Our ruler, {RULER}, has a reputation for good manners and keeping promises. At the Christmas reception the ruler thanked Austin by name for every December he has given the nation, and asked to be told plainly whenever the government gets something wrong.\n\nAustin, who has been waiting years for someone to ask him that, has brought a list."),
            ("ruler = { OR = { has_trait = charismatic has_trait = imposing } }",
             f"Our ruler, {RULER}, can hold a crowd in the palm of one hand. At the Christmas reception the two most famous people in [ROOT.GetCountry.GetName] spent the whole evening trying to out-toast each other.\n\nThe newspapers have called it a draw. Austin has called it a rematch."),
            ("ruler = { OR = { has_trait = innovative has_trait = meticulous } }",
             f"Our ruler, {RULER}, reads every report, checks every figure and asks about every new invention. At the Christmas reception the ruler and Austin found a corner and argued about railway gauges until the candles burned down.\n\nAustin calls it the best Christmas party he has ever been to."),
            ("ruler = { has_trait = pious }",
             f"Our ruler, {RULER}, is a person of deep faith, and spent Christmas Eve at prayer before the reception. The ruler asked Austin whether all the feasting and shopping had made the nation forget what the season is for.\n\nAustin thought about it for a long time, then said he hoped the season was for kindness, and that kindness was good for the economy too."),
            ("ruler = { OR = { has_trait = brave has_trait = reckless } }",
             f"Our ruler, {RULER}, has never been accused of caution. At the Christmas reception the ruler challenged Austin to a sleigh race through the palace gardens, and lost, narrowly, into the palace fountain.\n\nAustin has offered to call it a draw. The ruler has demanded a rematch next year."),
            ("ruler = { OR = { has_trait = arrogant has_trait = imperious has_trait = ambitious } }",
             f"Our ruler, {RULER}, believes in grand plans and expects to be obeyed. At the Christmas reception the ruler told Austin that the nation's Christmases should be bigger than anyone else's, and that the ruler's portrait should hang beside the tree.\n\nAustin said that sounded like a fine idea, as long as the economy was bigger too."),
            ("ruler = { age >= 65 }",
             f"Our ruler, {RULER}, has seen more Christmases than almost anyone in the country. At the Christmas reception the old ruler told Austin stories of Christmases long ago, before the letter from the North Pole, when the season was quiet and the factories were few.\n\nAustin listened to every word and asked what the ruler would most like the nation to be remembered for."),
            (None,
             f"Austin has met our ruler, {RULER}, at the Christmas reception in the palace. The two spent a long evening talking about the economy, the army, the price of coal and the best way to roast a goose.\n\nBy the end of the night the courtiers had noticed that the ruler was laughing. The question is what kind of friendship this should become."),
        ])

# ------------------------------------------------------------------ Austin's Christmas toast
m.mod("mca_toast_underdogs", "To the Underdogs", "Austin's toast to a nation fighting a stronger enemy has stiffened every spine.",
      "modifier_rifle_positive.dds", country_war_support_casualties_mult=-0.1)
m.mod("mca_toast_peace", "A Toast to Peace", "Austin's Christmas toast to peace has made the nation proud of its restraint.",
      "modifier_flag_positive.dds", country_legitimacy_base_add=5)
m.mod("mca_toast_top", "To the Greatest Economy in the World", "Austin's toast to the nation's economy has made every factory owner proud.",
      "modifier_coins_positive.dds", country_prestige_add=10)
m.mod("mca_toast_rebuild", "Back to Work", "After a hard year, Austin has asked the nation to roll up its sleeves.",
      "modifier_coins_positive.dds", country_construction_add=10)
m.mod("mca_toast_lessons", "The Lessons of Defeat", "Austin has made the army study every mistake of the last war.",
      "modifier_rifle_positive.dds", unit_morale_recovery_mult=0.1)
m.event(31, "Austin's Christmas Toast",
        "", "\"To [ROOT.GetCountry.GetName], and to next year!\"",
        [dict(text="Drink to that!", effect="mca_cheer_5 = yes"),
         dict(text="To the soldiers at the front.", trigger="is_at_war = yes",
              effect="add_modifier = { name = mca_toast_underdogs months = 12 }"),
         dict(text="To the greatest economy in the world.", trigger="gdp_ranking <= 3\nis_at_war = no",
              effect="add_modifier = { name = mca_toast_top months = 12 }"),
         dict(text="To the lessons we have learned.", trigger="has_variable = mca_lost_war_recently\nis_at_war = no",
              effect="add_modifier = { name = mca_toast_lessons months = 24 }"),
         dict(text="To another year of peace.", trigger="is_at_war = no\nNOT = { has_variable = mca_lost_war_recently }\ngdp_ranking > 3",
              effect="add_modifier = { name = mca_toast_peace months = 12 }"),
         dict(text="Back to work, all of us.", trigger="has_variable = mca_gdp_growth\nvar:mca_gdp_growth < 0",
              effect="add_modifier = { name = mca_toast_rebuild months = 12 }")],
        "middleeast_upperclass_party", icon="event_default.dds", portrait=True,
        immediate="if = { limit = { has_variable = mca_toast_alt } remove_variable = mca_toast_alt }\nelse = { set_variable = mca_toast_alt }\nmca_memory_next = yes",
        album=("option", "toast"),
        descs=[
            ("mca_at_war_with_stronger_foe = yes",
             "At the end of the Christmas dinner, Austin rises with his glass. \"This year we are at war with an enemy bigger and richer than we are,\" he says. \"Good. I have never liked fair fights. They are much less impressive when you win them.\"\n\nThe whole table stands to join him."),
            ("is_at_war = yes\nhas_variable = mca_toast_alt",
             "At the end of the Christmas dinner, Austin rises with his glass. \"I would like to drink to the people who are not at this table,\" he says. \"The ones in the trenches tonight, eating Christmas dinner out of a tin. Every one of them has a family who has set a place for them. Let us see that they come home to fill it.\""),
            ("is_at_war = yes",
             "At the end of the Christmas dinner, Austin rises with his glass, but he does not smile. \"There are empty chairs at a great many tables this Christmas,\" he says. \"We will drink to the soldiers, and then we will make sure they come home to a country worth coming home to.\""),
            ("has_variable = mca_lost_war_recently",
             "At the end of the Christmas dinner, Austin rises with his glass. \"We lost a war,\" he says. \"Every great nation in history has lost one. The great ones are the nations that learned something from it.\"\n\nHe sits down, takes out a notebook, and begins writing a list."),
            ("has_variable = mca_giants_slain\nvar:mca_giants_slain >= 3",
             "At the end of the Christmas dinner, Austin rises with his glass. \"[ROOT.GetCountry.MakeScope.Var('mca_giants_slain').GetValue|0] times now we have beaten a country that everyone said was stronger than us,\" he says. \"I would like to propose a toast to everyone who said so. Without them it would not have been half as much fun.\""),
            ("gdp_ranking = 1\nhas_variable = mca_toast_alt",
             "At the end of the Christmas dinner, Austin rises with his glass. \"Another year at the top,\" he says. \"The problem with being first is that there is nobody left to overtake, so this year I have decided to compete with last year's version of us. We are winning, but only just.\""),
            ("gdp_ranking = 1",
             "At the end of the Christmas dinner, Austin rises with his glass. \"Ours is the greatest economy in the world,\" he says, \"which means that every other country is now trying to catch us. I find that I prefer being chased to doing the chasing. Let us keep it that way.\""),
            ("has_variable = mca_gdp_growth\nvar:mca_gdp_growth < 0\nhas_variable = mca_toast_alt",
             "At the end of the Christmas dinner, Austin rises with his glass, but keeps it short. \"The ledgers are red this year,\" he says. \"So are my coat and the holly, and nobody has ever complained about those. We will turn the ledgers around by next Christmas. I have already started on the list.\""),
            ("has_variable = mca_gdp_growth\nvar:mca_gdp_growth < 0",
             "At the end of the Christmas dinner, Austin rises with his glass. \"It has been a hard year,\" he says. \"The economy shrank, and some of you lost money, and some of you lost your jobs. I have read every report. Next year will be better, and I am going to make sure of it.\""),
            ("gdp_ranking <= 5\nhas_variable = mca_toast_alt",
             "At the end of the Christmas dinner, Austin rises with his glass. \"I have been reading the newspapers of the four countries ahead of us,\" he says. \"They are all worried about something. I would like us to be the thing they are worried about.\""),
            ("gdp_ranking <= 5",
             "At the end of the Christmas dinner, Austin rises with his glass. \"We are one of the five great economies of the world,\" he says. \"Which means there are still four to catch. I have the list right here.\""),
            ("has_variable = mca_growth_streak\nvar:mca_growth_streak >= 3\nhas_variable = mca_toast_alt",
             "At the end of the Christmas dinner, Austin rises with his glass. \"Another good year,\" he says. \"I have stopped counting them, which my accountant tells me is a terrible idea. So he has counted them for me: [ROOT.GetCountry.MakeScope.Var('mca_growth_streak').GetValue|0]. To the accountant!\""),
            ("has_variable = mca_growth_streak\nvar:mca_growth_streak >= 3",
             "At the end of the Christmas dinner, Austin rises with his glass. \"[ROOT.GetCountry.MakeScope.Var('mca_growth_streak').GetValue|0] good years in a row,\" he says. \"I am told that this is called momentum. I would like a great deal more of it.\""),
            ("has_variable = mca_tier_4\nhas_variable = mca_toast_alt",
             "At the end of the Christmas dinner, Austin rises with his glass. \"They tell me that the Christmas Cheer in this country can now be measured from the North Pole,\" he says. \"I have written to Santa to ask whether that is true. He has not replied, which I take as a yes.\""),
            ("var:mca_christmases >= 20",
             "At the end of the Christmas dinner, Austin rises with his glass and looks around the table for a long moment. \"We have spent [ROOT.GetCountry.MakeScope.Var('mca_christmases').GetValue|0] Christmases together now,\" he says. \"Some of the faces have changed. The country has changed more. I would like to drink to everyone who was here at the first one, and to everyone who will be here at the next.\""),
            ("mca_warm_christmas = yes\nhas_variable = mca_toast_alt",
             "At the end of the Christmas dinner, Austin rises with his glass, which is sweating as badly as he is. \"To Christmas in the sunshine,\" he says. \"Somewhere in the north, a man in a fur coat is shoveling snow off his doorstep. Let us drink to him, and then let us go and sit in the shade.\""),
            ("has_variable = mca_toast_alt",
             "At the end of the Christmas dinner, Austin rises with his glass. \"I tried to write a speech this year,\" he says, \"and it came out as a list of things to do next year. So I will spare you the speech. Merry Christmas. The list will be on everyone's desk on the second of January.\""),
            (None,
             "At the end of the Christmas dinner, Austin rises with his glass. \"No great victories this year,\" he says, \"and no great disasters. Just a country getting a little stronger, a little richer and a little kinder. I will drink to that every Christmas for the rest of my life.\""),
        ])

# ------------------------------------------------------------------ after a defeat
m.mod("mca_defeat_resolve", "Austin's Resolve", "Austin refuses to let one defeat define the nation.",
      "modifier_flag_positive.dds", country_legitimacy_base_add=5)
# Austin remembers an earlier choice at the end of every toast (see content_album.py)
MEMORY = "\n\n[ROOT.GetCountry.GetCustom('mca_memory')]"
m.loc = [(k, t + MEMORY) if re.fullmatch(r"mca_world\.31\.d\d+", k) else (k, t) for k, t in m.loc]

m.event(32, "Austin After the Defeat",
        "The peace terms have been signed, and they are not in our favor. [SCOPE.sCountry('mca_victor').GetName] has taken what it wanted, and the mood in [ROOT.GetCountry.GetName] is grim.\n\nAustin has not given a speech. Instead he has been seen walking through the capital, shaking hands with returning soldiers, and asking each of them what went wrong. He has filled three notebooks.",
        "\"A stronger opponent is just a lesson you haven't finished yet.\"",
        [dict(text="Learn every lesson of the war.", effect="add_modifier = { name = mca_toast_lessons months = 36 }"),
         dict(text="Stand with Austin and the nation.", effect="add_modifier = { name = mca_defeat_resolve months = 36 }")],
        "middleeast_battlefield_trenches", icon="event_military.dds", portrait=True,
        trigger="is_player = yes\nexists = var:mca_last_victor",
        immediate="var:mca_last_victor = { save_scope_as = mca_victor }\nset_variable = { name = mca_lost_war_recently days = 1825 }",
        extra="cooldown = { months = 24 }")


