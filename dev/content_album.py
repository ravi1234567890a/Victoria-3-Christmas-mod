"""The Christmas Album, the year summary, Austin's memories, the world's answer to our
Christmas, Baron Humbug's growing threat, the Legend's epilogue, and the one-line option
summaries (added in 6.8).

The album counts what each campaign has seen. Other modules mark their entries with
album=(...) in Module.event; the hand-written events call mca_album_mark directly.
"""
import os, re
from mcalib import Module, ALBUM, SRC, summary_text, money_atoms

m = Module("mca_album", "mca_album")

CATS = [("fest", "Christmas festivities"), ("local", "Festivals and local customs"),
        ("ages", "Christmas Through the Ages"), ("toast", "Austin's toasts"),
        ("end", "Story endings"), ("chron", "Chronicle dedications")]
VAR = "[GetPlayer.MakeScope.Var('{}').GetValue|0]"

# ------------------------------------------------------------ album bookkeeping
m.effects.append("""# Marks one album entry as seen and counts it in its category, once.
# Called as mca_album_mark = { FLAG = mca_seen_x CAT = fest }
mca_album_mark = {
	if = {
		limit = { NOT = { has_variable = $FLAG$ } }
		set_variable = $FLAG$
		mca_album_init = yes
		change_variable = { name = mca_album_$CAT$ add = 1 }
	}
}
""")
m.effects.append("mca_album_init = {\n" + "".join(
    f"\tif = {{ limit = {{ NOT = {{ has_variable = mca_album_{c} }} }} set_variable = {{ name = mca_album_{c} value = 0 }} }}\n"
    for c, _ in CATS) +
    "\tif = { limit = { NOT = { has_variable = mca_wishes_granted } } set_variable = { name = mca_wishes_granted value = 0 } }\n}\n")
for c, label in CATS:
    m.L(f"mca_album_l_{c}", label)
m.L("mca_album_l_decor", "Decorations on the tree")

# Each December: open the album
m.event(1, "", "", "", [], "", hidden=True, trigger="is_player = yes",
        immediate="""mca_album_init = yes
if = { limit = { NOT = { has_journal_entry = je_mca_album } } add_journal_entry = { type = je_mca_album } }""")

# How the world answers our Christmas: called by the decisions Light the National Christmas
# Tree (a neighbour copies it) and Send Christmas Greetings (a friend writes back). At most
# one answer a season, and not every year.
def answer(eid, target, limit):
    m.event(eid, "", "", "", [], "", hidden=True,
            trigger="is_player = yes\nNOT = { has_variable = mca_album_answered }",
            immediate=f"""random = {{
	chance = 60
	random_country = {{
		limit = {{
{limit}
		}}
		save_scope_as = mca_album_pick
	}}
	if = {{
		limit = {{ exists = scope:mca_album_pick }}
		set_variable = {{ name = mca_album_friend value = scope:mca_album_pick days = 60 }}
		set_variable = {{ name = mca_album_answered days = 300 }}
		trigger_event = {{ id = mca_album.{target} days = 10 popup = yes }}
	}}
}}""")
answer(2, 10, "\t\t\tNOT = { this = root }\n\t\t\tis_adjacent_to_country = root\n\t\t\trelations:root >= relations_threshold:cordial")
answer(3, 11, "\t\t\tNOT = { this = root }\n\t\t\trelations:root >= relations_threshold:cordial")

FRIEND = "[SCOPE.sCountry('mca_album_friend').GetName]"
SAVE_F = "var:mca_album_friend = { save_scope_as = mca_album_friend }"
m.mod("mca_album_tree_gift", "The Tree Across the Border", "Our neighbors put up a Christmas tree just like ours, and we sent them the decorations for it.",
      "modifier_flag_positive.dds", country_influence_add=10)
m.mod("mca_album_tree_first", "Whose Idea Was It?", "The newspapers have made sure the whole world knows which country had the tree first.",
      "modifier_flag_positive.dds", country_prestige_add=5)
m.event(10, "A Tree Across the Border",
        f"{FRIEND} has put up a great Christmas tree in its capital, and its newspapers admit that it is modeled on ours, right down to the star on top. Crowds have come from all over the country to see it lit.\n\nTheir ambassador has called at the palace with a request: would Austin come and light it?",
        "\"Imitation is the sincerest form of Christmas.\"",
        [dict(text="Send Austin to light it.", effect="change_relations = { country = scope:mca_album_friend value = 15 }\nmca_cheer_5 = yes"),
         dict(text="Send them a box of our best decorations.", effect="change_relations = { country = scope:mca_album_friend value = 10 }\nadd_modifier = { name = mca_album_tree_gift months = 24 }"),
         dict(text="Make sure everyone knows whose idea it was.", effect="change_relations = { country = scope:mca_album_friend value = -5 }\nadd_modifier = { name = mca_album_tree_first months = 12 }")],
        "unspecific_world_fair", icon="event_map.dds",
        trigger="is_player = yes\nexists = var:mca_album_friend", immediate=SAVE_F,
        after="remove_variable = mca_album_friend", album=("event", "fest"))

m.mod("mca_album_carolers", "Carolers From Abroad", "A choir from a friendly country sang in our capital this Christmas.",
      "modifier_flag_positive.dds", country_influence_add=10)
m.event(11, "Christmas Cards From Abroad",
        f"A sack of Christmas cards has arrived from {FRIEND}. Its government has sent one to every ministry in [ROOT.GetCountry.GetName], and its newspapers have printed our own Christmas card on their front pages.\n\nAustin has pinned theirs above his desk, beside the letter from the North Pole.",
        "\"A card is a small thing to send, and a big thing to get.\"",
        [dict(text="Write back to every one of them.", effect="change_relations = { country = scope:mca_album_friend value = 15 }\nmca_cheer_5 = yes"),
         dict(text="Invite their carolers to sing in our capital.", effect="change_relations = { country = scope:mca_album_friend value = 10 }\nadd_modifier = { name = mca_album_carolers months = 12 }")],
        "unspecific_signed_contract", icon="event_newspaper.dds",
        trigger="is_player = yes\nexists = var:mca_album_friend", immediate=SAVE_F,
        after="remove_variable = mca_album_friend", album=("event", "fest"))

# ------------------------------------------------------------ pacing
# A storyline event is due this December, so the December event skips its second
# festive pop-up (the one on day 15).
m.triggers.append("""mca_storyline_this_december = {
	OR = {
		has_variable = mca_road_stage
		AND = {
			NOT = { has_variable = mca_frost_done }
			var:mca_christmases >= 8
			OR = {
				has_variable = mca_humbug_done
				var:mca_christmases >= 14
			}
		}
		AND = {
			OR = {
				has_variable = mca_path_industry
				has_variable = mca_path_reform
				has_variable = mca_path_concord
			}
			NOT = { has_variable = mca_path_done }
			NOT = { has_variable = mca_path_fresh }
		}
	}
}
""")

# ------------------------------------------------------------ the year summary (New Year's Eve)
m.L("mca_ys_head", "This year in the Christmas ledgers:")
m.L("mca_ys_l_cheer", "Christmas Cheer:")
m.L("mca_ys_l_ledger", "The economy:")
m.L("mca_ys_l_wishes", "Austin's wishes granted:")
m.L("mca_ys_l_decor", "Decorations on the tree:")
m.L("mca_ys_l_humbug", "Baron Humbug:")
m.L("mca_ys_l_story", "Austin's story:")
m.L("mca_ys_tier_0", "no milestone reached yet")
for k, t in [("boom", "a boom year"), ("growth", "a good year"), ("flat", "a flat year"),
             ("recession", "a hard year"), ("none", "no report yet")]:
    m.L(f"mca_ys_ledger_{k}", t)
m.L("mca_ys_humbug_none", "not heard from yet")
m.L("mca_ys_humbug_on", "the rivalry goes on")
m.L("mca_ys_humbug_wins", "he has beaten us [ROOT.GetCountry.MakeScope.Var('mca_humbug_wins').GetValue|0] times")
m.L("mca_ys_humbug_beaten", "beaten")
m.L("mca_ys_humbug_bought", "bought out")
m.L("mca_ys_story_road", "the Long Road Back after the war")
m.L("mca_ys_story_frost", "the fight with the Frost King")
m.L("mca_ys_story_vision", "the Grand Vision")
m.L("mca_ys_story_legend", "a legend")
m.L("mca_ys_story_none", "a quiet chapter")
m.customloc.append("""mca_ys_tier = {
	type = country
	text = { trigger = { has_variable = mca_tier_4 } localization_key = mca_cheer_tier_4 }
	text = { trigger = { has_variable = mca_tier_3 } localization_key = mca_cheer_tier_3 }
	text = { trigger = { has_variable = mca_tier_2 } localization_key = mca_cheer_tier_2 }
	text = { trigger = { has_variable = mca_tier_1 } localization_key = mca_cheer_tier_1 }
	text = { localization_key = mca_ys_tier_0 fallback = yes }
}

mca_ys_ledger = {
	type = country
	text = { trigger = { NOT = { has_variable = mca_gdp_growth } } localization_key = mca_ys_ledger_none }
	text = { trigger = { var:mca_gdp_growth >= 0.08 } localization_key = mca_ys_ledger_boom }
	text = { trigger = { var:mca_gdp_growth >= 0.02 } localization_key = mca_ys_ledger_growth }
	text = { trigger = { var:mca_gdp_growth > -0.02 } localization_key = mca_ys_ledger_flat }
	text = { localization_key = mca_ys_ledger_recession fallback = yes }
}

mca_ys_humbug = {
	type = country
	text = { trigger = { has_variable = mca_humbug_bought } localization_key = mca_ys_humbug_bought }
	text = { trigger = { has_variable = mca_humbug_done } localization_key = mca_ys_humbug_beaten }
	text = { trigger = { has_variable = mca_humbug_wins var:mca_humbug_wins >= 1 } localization_key = mca_ys_humbug_wins }
	text = { trigger = { has_variable = mca_humbug_stage } localization_key = mca_ys_humbug_on }
	text = { localization_key = mca_ys_humbug_none fallback = yes }
}

mca_ys_story = {
	type = country
	text = { trigger = { has_variable = mca_legacy } localization_key = mca_ys_story_legend }
	text = { trigger = { has_variable = mca_road_stage } localization_key = mca_ys_story_road }
	text = { trigger = { has_variable = mca_frost_stage } localization_key = mca_ys_story_frost }
	text = { trigger = { OR = { has_variable = mca_path_industry has_variable = mca_path_reform has_variable = mca_path_concord } NOT = { has_variable = mca_path_done } } localization_key = mca_ys_story_vision }
	text = { localization_key = mca_ys_story_none fallback = yes }
}
""")

# ------------------------------------------------------------ Austin remembers (added to his Christmas toast)
# mca_memory_turn moves on one step each Christmas toast, so a different memory comes up each year.
MEM = [
    (0, "has_variable = mca_first_gift var:mca_first_gift = 1", "first_gifts",
     "Later, Austin tells the table about the very first Christmas, when the government sent a present to every province. \"Some of those presents were socks,\" he admits. \"People still write to thank me for them.\""),
    (0, "has_variable = mca_first_gift var:mca_first_gift = 2", "first_banquet",
     "Later, Austin remembers the banquet that opened the very first Christmas season, when the soup ran out before the speeches did. \"We have improved since then,\" he says. \"The speeches are shorter.\""),
    (0, "has_variable = mca_first_gift var:mca_first_gift = 3", "first_peace",
     "Later, Austin remembers the very first Christmas, when the government asked every faction in the country to keep the peace for the season. \"Most of them did,\" he says. \"I kept a list of the ones who did not.\""),
    (1, "has_variable = mca_humbug_bought", "humbug_bought",
     "Somebody mentions Baron Humbug, and the table goes quiet. Austin has never quite forgiven the government for buying the Baron out instead of beating him. \"The most expensive Christmas present in history,\" he says, \"and I never even saw his face.\""),
    (1, "has_variable = mca_humbug_done", "humbug_beaten",
     "Somebody mentions Baron Humbug, and the whole table cheers. Austin still carries the newspaper from the night the nation beat him, folded in the inside pocket of his scarlet coat."),
    (1, "has_variable = mca_humbug_wins var:mca_humbug_wins >= 1", "humbug_losing",
     "Somebody mentions Baron Humbug, and Austin's face darkens. \"He has beaten us [ROOT.GetCountry.MakeScope.Var('mca_humbug_wins').GetValue|0] times,\" he says. \"I have counted every one. Next year is ours.\""),
    (3, "has_variable = mca_ruler_choice var:mca_ruler_choice = 1", "ruler_friends",
     "Austin and the ruler sit side by side at the dinner, as they have every Christmas since the night they became friends."),
    (3, "has_variable = mca_ruler_choice var:mca_ruler_choice = 2", "ruler_advice",
     "Before dessert, Austin hands the ruler a thick envelope of economic advice for the year ahead, as he has every Christmas since they met. The ruler has learned not to open it at the table."),
    (3, "has_variable = mca_ruler_choice var:mca_ruler_choice = 3", "ruler_distance",
     "Austin and the ruler nod politely to each other from opposite ends of the table, as they have since they first met. Nobody can remember them ever sitting side by side."),
    (4, "has_variable = mca_road_ended", "road",
     "Austin's last toast of the night is to the soldiers of the lost war. \"We came home,\" he says. \"It took three Christmases, but we came home.\""),
    (5, "has_variable = mca_frost_end var:mca_frost_end = 1", "frost_broken",
     "Cornelius Frostwick's name comes up, and Austin smiles. The Frost King's trusts were broken up years ago, and his old toy factories now belong to the people who work in them."),
    (5, "has_variable = mca_frost_end var:mca_frost_end = 2", "frost_redeemed",
     "Cornelius Frostwick is at the table again this year, as he has been every Christmas since his second chance. He brought the pudding. Nobody has asked what it cost."),
    (5, "has_variable = mca_frost_end var:mca_frost_end = 3", "frost_compact",
     "A Frostwick box sits under the tree, as one has every year since the Christmas Compact. Austin checks the price tag on each of them."),
    (5, "has_variable = mca_frost_end var:mca_frost_end = 4", "frost_grip",
     "A Frostwick scarf still hangs by the door, unworn. Austin says it will stay that way."),
]
for _, _, k, t in MEM:
    m.L(f"mca_mem_{k}", t)
m.L("mca_mem_wish_lead", "Austin raises his glass once more, to the wish that came true:")
m.L("mca_mem_wish_tail", "\"I still have the letter,\" he says. \"I read it every Christmas Eve.\"")
m.L("mca_mem_none", "")
mem_lines = []
for turn, trig, k, _ in MEM:
    mem_lines.append(f"\ttext = {{\n\t\ttrigger = {{ has_variable = mca_memory_turn var:mca_memory_turn = {turn} {trig} }}\n\t\tlocalization_key = mca_mem_{k}\n\t}}")
from content_wishes import W
for i, w in enumerate(W, 1):
    k = w["key"]
    # the Miracle event's own title names the wish ("A Christmas Miracle: ...")
    m.L(f"mca_mem_wish_{k}", f"$mca_mem_wish_lead$ $mca_wish_{k}_miracle_t$. $mca_mem_wish_tail$")
    mem_lines.append(f"\ttext = {{\n\t\ttrigger = {{ has_variable = mca_memory_turn var:mca_memory_turn = 2 has_variable = mca_last_wish var:mca_last_wish = flag:{k} }}\n\t\tlocalization_key = mca_mem_wish_{k}\n\t}}")
mem_lines.append("\ttext = {\n\t\tlocalization_key = mca_mem_none\n\t\tfallback = yes\n\t}")
m.customloc.append("mca_memory = {\n\ttype = country\n" + "\n".join(mem_lines) + "\n}\n")
m.effects.append("""# Moves Austin's memory on to the next subject (called by his Christmas toast)
mca_memory_next = {
	if = { limit = { NOT = { has_variable = mca_memory_turn } } set_variable = { name = mca_memory_turn value = 0 } }
	else_if = { limit = { var:mca_memory_turn >= 5 } set_variable = { name = mca_memory_turn value = 0 } }
	else = { change_variable = { name = mca_memory_turn add = 1 } }
}
""")

# ------------------------------------------------------------ Baron Humbug comes back stronger
m.L("mca_humbug_d_1", "Baron Humbug is back, and he has learned from last time. He has hired the best lawyers in the country, bought two more newspapers, and put the same bill before parliament: abolish Christmas as a public holiday. On the eve of the vote, Austin faces him again across a packed chamber.")
m.L("mca_humbug_d_2", "For the third time, Baron Humbug's bill to abolish Christmas is before parliament. He has beaten us twice, and every win has made him richer and bolder. This year he has bought a railway line and stopped every Christmas train running on it until the vote. Austin is waiting for him in the chamber, with the whole country watching.")
m.L("mca_humbug_d_3", "Baron Humbug has beaten us [ROOT.GetCountry.MakeScope.Var('mca_humbug_wins').GetValue|0] times. He no longer bothers to bribe members of parliament one by one: he simply owns the companies they work for. The bill to abolish Christmas is back, and the Baron has sent Austin a note: \"Same time next year?\"\n\nAustin has torn it up. He says this is the year.")
m.L("mca_humbug_escalate_tt", "Baron Humbug has beaten us [ROOT.GetCountry.MakeScope.Var('mca_humbug_wins').GetValue|0] times, and each win makes him harder to beat: our chance is 5 points lower for every win, up to 15 points.")
m.L("mca_humbug_bribe_opt", "Take the Baron's money and keep Christmas quiet this year (he pays [ROOT.GetCountry.MakeScope.Var('mca_humbug_bribe_pct').GetValue|0]% of a year's GDP).")
m.L("mca_humbug_bribe_tt", "Baron Humbug wins this round, and he comes back next December stronger than before. His offer grows each time he wins, up to 3% of GDP.")
m.L("mca_humbug_comeback_tt", "If we win after he has beaten us twice or more, the nation gets an extra reward for the comeback.")
m.mod("mca_humbug_triumphant_2", "Baron Humbug Triumphant Again", "The Baron has won again. His newspapers say Christmas is a habit the nation is growing out of.",
      "modifier_flag_negative.dds", country_legitimacy_base_add=-8, country_prestige_add=-5)
m.mod("mca_humbug_triumphant_3", "Baron Humbug Unstoppable", "Baron Humbug has won so often that people have started to believe him.",
      "modifier_flag_negative.dds", country_legitimacy_base_add=-10, country_prestige_add=-10, building_throughput_add=-0.01)
m.mod("mca_humbug_bribed", "The Baron's Money", "We took Baron Humbug's money and kept Christmas quiet. Everyone knows it.",
      "modifier_coins_negative.dds", country_legitimacy_base_add=-5)
m.mod("mca_humbug_comeback", "The Comeback Against Baron Humbug", "He beat us again and again, and in the end we beat him. The whole country remembers.",
      "modifier_statue_positive.dds", country_prestige_add=15, country_legitimacy_base_add=5)
m.values.append("""# Baron Humbug's offer: 1% of a year's GDP for each time he has beaten us, up to 3%
mca_humbug_bribe_value = {
	value = gdp
	multiply = 0.01
	multiply = var:mca_humbug_bribe_pct
}
""")
m.effects.append("""# The showdown with Baron Humbug is won by rallying the nation
mca_humbug_rally_win = {
	add_modifier = { name = mca_humbug_defeated }
	set_variable = mca_humbug_done
	mca_cheer_20 = yes
	if = {
		limit = { has_variable = mca_humbug_wins var:mca_humbug_wins >= 2 }
		add_modifier = { name = mca_humbug_comeback months = 120 }
		mca_cheer_10 = yes
	}
	mca_album_mark = { FLAG = mca_seen_end_humbug_rally CAT = end }
}

# Baron Humbug wins the showdown; each win makes his next comeback stronger
mca_humbug_rally_lose = {
	if = { limit = { NOT = { has_variable = mca_humbug_wins } } set_variable = { name = mca_humbug_wins value = 0 } }
	change_variable = { name = mca_humbug_wins add = 1 }
	if = { limit = { var:mca_humbug_wins >= 3 } add_modifier = { name = mca_humbug_triumphant_3 months = 12 } }
	else_if = { limit = { var:mca_humbug_wins = 2 } add_modifier = { name = mca_humbug_triumphant_2 months = 12 } }
	else = { add_modifier = { name = mca_humbug_triumphant months = 12 } }
	mca_cheer_minus_10 = yes
}
""")
ALBUM.setdefault("end", set()).update({"mca_seen_end_humbug_rally"})

# ------------------------------------------------------------ the Legend's epilogue
m.mod("mca_austin_tang_day", "Austin Tang Day", "Austin's Christmas birthday is a national holiday, and every town holds a parade in his scarlet coat.",
      "modifier_statue_positive.dds", country_legitimacy_base_add=5, state_standard_of_living_add=0.5)
m.mod("mca_austin_tang_schools", "The Austin Tang Schools", "Schools in Austin's name teach every child to write, starting with a letter to Santa.",
      "modifier_statue_positive.dds", country_weekly_innovation_mult=0.05, country_prestige_add=10)
C = "[ROOT.GetCountry.MakeScope.Var('mca_christmases').GetValue|0]"
WG = "[ROOT.GetCountry.MakeScope.Var('mca_wishes_granted').GetValue|0]"
RV = "[ROOT.GetCountry.MakeScope.Var('mca_rival_rungs').GetValue|0]"
m.event(30, "The Legend of Austin Tang: Epilogue",
        f"The statue in the main square was unveiled this morning. Austin was not there. He was found that afternoon in a schoolroom at the edge of the capital, helping a class of children write their letters to Santa.\n\nThe newspapers have tried to add it all up: {C} Christmases since the letter from the North Pole, {WG} of Austin's wishes come true, {RV} rivals overtaken, and Baron Humbug out of the way at last. Austin says they have missed the most important number: how many children will write to Santa next year.\n\nThe last page of his Christmas album is still blank. What should the nation write on it?",
        "\"Merry Christmas, everyone.\"",
        [dict(text="Make his birthday a national holiday: Austin Tang Day.", effect="add_modifier = { name = mca_austin_tang_day }\nmca_cheer_25 = yes"),
         dict(text="Found schools in his name, where every child learns to write a wish.", effect="add_modifier = { name = mca_austin_tang_schools }\nmca_cheer_25 = yes")],
        "unspecific_world_fair", icon="event_default.dds", portrait=True,
        trigger="is_player = yes\nhas_variable = mca_legacy\nNOT = { has_variable = mca_epilogue_done }",
        immediate="set_variable = mca_epilogue_done", album=("option", "end"))

# ------------------------------------------------------------ option summaries: the words
m.L("mca_sum_lead", "In short:")
m.L("mca_sum_cheer", "Christmas Cheer")
m.L("mca_sum_authority", "Authority")
m.L("mca_sum_legitimacy", "Legitimacy")


def hand_album_flags():
    """Album entries marked in the hand-written events, by category."""
    out = {}
    for f in ("events/merry_christmas_austin_events.txt",):
        text = open(os.path.join(SRC, f), encoding="utf-8-sig").read()
        for flag, cat in re.findall(r"mca_album_mark = \{ FLAG = (\w+) CAT = (\w+) \}", text):
            out.setdefault(cat, set()).add(flag)
    return out


def finish(summary_keys):
    """Called by dev/generate.py once every module is loaded."""
    words = set()
    for k in summary_keys:
        m.L(k, summary_text(k))
        words.update(re.findall(r"\$mca_sum_w_(\w+)\$", summary_text(k)))
    for suffix, text in money_atoms().items():
        if suffix in words:
            m.L(f"mca_sum_w_{suffix}", text)
    seen = {c: set(ALBUM.get(c, set())) for c, _ in CATS}
    for c, flags in hand_album_flags().items():
        seen.setdefault(c, set()).update(flags)
    total = {c: len(seen[c]) for c, _ in CATS}
    lines = [f"$mca_album_l_{c}$: {VAR.format('mca_album_' + c)} / {total[c]}" for c, _ in CATS]
    lines.append(f"$mca_album_l_decor$: {VAR.format('mca_rival_rungs')} / 5")
    status = "\n".join(lines)
    goal = sum(total.values()) + 5
    value = "\n".join(f"\tadd = root.var:mca_album_{c}" for c, _ in CATS)
    m.je("je_mca_album", "Austin's Christmas Album",
         "Austin keeps an album of everything this campaign's Christmases have brought: the festivities, the festivals, the toasts, the decorations on the tree, and how each story ended. Every campaign keeps an album of its own, and no single campaign can fill every page, so a new campaign brings new pages.",
         status,
         f"""activation_description = {{
	always = yes
}}
outcome = {{
	header = je_standard_completion_header
	effect_header = je_standard_on_completion_header
	color = "gold_positive"
	conclusion_desc = je_standard_completion_conclusion_desc
	trigger = {{
		always = no
	}}
}}
current_value = {{
	value = 0
{value}
	if = {{ limit = {{ root = {{ has_variable = mca_rival_rungs }} }} add = root.var:mca_rival_rungs }}
}}
goal_add_value = {{
	value = {goal}
}}
weight = 40
progressbar = yes""", icon="event_default.dds")
    # the journal entry's progress line is the same as its status
