"""The Christmas Rivalry: climb the tree of nations one rival at a time.

Each campaign the game picks the next bigger economy as our rival (or, if we
choose, the biggest one of all). Overtake it and our nation hangs a new
decoration on its tree, a permanent and growing bonus, and the next rival up is
chosen. At the top, we must keep the Star on Top of the Tree for ten Christmases.
Rival events arrive every winter while a rivalry runs.
"""
from mcalib import Module

m = Module("mca_rivalry", "mca_rival")
R = "[SCOPE.sCountry('mca_rival').GetName]"
SAVE = "if = { limit = { exists = var:mca_rival } var:mca_rival = { save_scope_as = mca_rival } }"
REQ = "is_player = yes\nexists = var:mca_rival\nNOT = { var:mca_rival = root }"

m.values.append("""# Our GDP as a percent of our rival's. Country scope.
mca_rival_ratio = {
	value = 0
	if = {
		limit = { exists = var:mca_rival }
		value = gdp
		divide = { value = var:mca_rival.gdp min = 1 }
		multiply = 100
	}
}

# How much stronger our rival is: 1 when it is close to our size, 1.5 when its
# economy is half again bigger than ours, 2 when it is two and a half times bigger.
# Rival pushbacks cost more, and hit harder, the stronger the rival is.
mca_rival_strength = {
	value = 1
	if = {
		limit = { exists = var:mca_rival mca_rival_ratio < 67 }
		add = 0.5
	}
	if = {
		limit = { exists = var:mca_rival mca_rival_ratio < 40 }
		add = 0.5
	}
}

# Treasury costs and gains in rival events, scaled by the rival's strength
mca_rival_small_cost = {
	value = gdp
	multiply = -0.005
	multiply = mca_rival_strength
}
mca_rival_big_cost = {
	value = gdp
	multiply = -0.01
	multiply = mca_rival_strength
}
""")

# ------------------------------------------------------------ decorations (one per rival overtaken)
DECOR = [("Tinsel on the Tree", 5, 0.005, 5), ("A Glass Bauble", 10, 0.01, 10), ("The Candy Cane", 15, 0.015, 15),
         ("The Silver Bell", 20, 0.02, 20), ("The Golden Angel", 25, 0.025, 25)]
for n, (name, pres, thr, inf) in enumerate(DECOR, 1):
    m.mod(f"mca_rung_{n}", f"Our Tree: {name}",
          f"We have overtaken {n} rival{'s' if n > 1 else ''} in the Christmas Rivalry. Every rival we pass hangs a new decoration on the nation's tree.",
          "modifier_statue_positive.dds", country_prestige_add=pres, building_throughput_add=thr, country_influence_add=inf)
rung_update = "\n".join(
    f"{'if' if n == 1 else 'else_if'} = {{ limit = {{ var:mca_rival_rungs = {n} }} add_modifier = {{ name = mca_rung_{n} }} }}"
    for n in range(1, 6)) + "\nelse = { add_modifier = { name = mca_rung_5 } }"
rung_clear = " ".join(f"remove_modifier = mca_rung_{n}" for n in range(1, 6))
m.effects.append(f"""# Hangs the decoration for the number of rivals overtaken so far
mca_rival_update_decoration = {{
	{rung_clear}
	{rung_update.replace(chr(10), chr(10) + chr(9))}
}}
""")

m.mod("mca_star_on_top", "The Star on Top of the Tree", "Ours is the greatest economy in the world. Every rival wants to take the star from us.",
      "modifier_statue_positive.dds", country_prestige_add=25, country_influence_add=25)
m.mod("mca_ten_christmases_on_top", "Ten Christmases on Top", "For ten Christmases running, no economy in the world was greater than ours. The star is ours for good.",
      "modifier_statue_positive.dds", country_prestige_add=40, building_throughput_add=0.02, country_influence_add=15, country_legitimacy_base_add=5)
m.mod("mca_rival_bold_victory", "The Boldest Christmas Wish", "We skipped every smaller rival and went straight for the giant, and won.",
      "modifier_rifle_positive.dds", country_prestige_add=30, country_war_support_battles_increase_mult=0.1)
m.mod("mca_rival_gloat", "We Passed Them in the Snow", "The whole country is still talking about the day we overtook our rival.",
      "modifier_flag_positive.dds", country_prestige_add=15, country_legitimacy_base_add=5)
m.mod("mca_rival_gracious", "A Gracious Overtaking", "We overtook our rival and sent its government a hamper. The world liked that.",
      "modifier_flag_positive.dds", country_influence_add=20, country_infamy_decay_mult=0.2)

# ------------------------------------------------------------ journal entries
m.je("je_mca_rival_climb", "The Christmas Rivalry",
     "Austin has picked a rival: an economy bigger than ours that he means to pass. Every winter the rival will push back. Overtake it, and the nation hangs a new decoration on its tree.",
     "Overtake our rival: reach 100 percent of its GDP.",
     """activation_description = {
	always = yes
}
status_desc = {
	first_valid = {
		triggered_desc = {
			trigger = { root = { has_variable = mca_rival_rungs var:mca_rival_rungs >= 5 } }
			desc = je_mca_rival_tree_5
		}
		triggered_desc = {
			trigger = { root = { has_variable = mca_rival_rungs var:mca_rival_rungs >= 4 } }
			desc = je_mca_rival_tree_4
		}
		triggered_desc = {
			trigger = { root = { has_variable = mca_rival_rungs var:mca_rival_rungs >= 3 } }
			desc = je_mca_rival_tree_3
		}
		triggered_desc = {
			trigger = { root = { has_variable = mca_rival_rungs var:mca_rival_rungs >= 2 } }
			desc = je_mca_rival_tree_2
		}
		triggered_desc = {
			trigger = { root = { has_variable = mca_rival_rungs var:mca_rival_rungs >= 1 } }
			desc = je_mca_rival_tree_1
		}
		triggered_desc = {
			desc = je_mca_rival_tree_0
		}
	}
}
outcome = {
	header = je_standard_completion_header
	effect_header = je_standard_on_completion_header
	color = "gold_positive"
	conclusion_desc = je_standard_completion_conclusion_desc
	trigger = {
		scope:journal_entry = { is_goal_complete = yes }
	}
	effect = {
		trigger_event = { id = mca_rival.2 popup = yes }
	}
}
outcome = {
	flags = { hidden invalid_outcome }
	conclusion_desc = je_standard_failure_conclusion_desc
	trigger = { NOT = { exists = var:mca_rival } }
	effect = { trigger_event = { id = mca_rival.5 popup = yes } }
}
outcome = {
	header = JOURNAL_ENTRY_TIMEOUT
	effect_header = JOURNAL_ENTRY_ON_TIMEOUT
	flags = { timeout }
	conclusion_desc = JOURNAL_ENTRY_TIMEOUT_CONCLUSION_DESC
	effect = { trigger_event = { id = mca_rival.6 popup = yes } }
}
timeout = 7300
on_yearly_pulse = {
	random_events = {
		chance_to_happen = 60
		100 = mca_rival.10
		100 = mca_rival.11
		100 = mca_rival.12
		100 = mca_rival.13
		100 = mca_rival.14
		100 = mca_rival.15
		100 = mca_rival.16
		100 = mca_rival.17
		100 = mca_rival.18
		100 = mca_rival.19
		100 = mca_rival.20
		100 = mca_rival.21
		100 = mca_rival.22
		100 = mca_rival.24
		100 = mca_rival.25
		100 = mca_rival.26
		100 = mca_rival.23
	}
}
current_value = {
	value = root.mca_rival_ratio
}
goal_add_value = {
	value = 100
	subtract = root.mca_rival_ratio
	min = 1
}
weight = 60
progressbar = yes""", icon="event_scales.dds", group="je_group_foreign_affairs")

m.je("je_mca_rival_crown", "The Star on Top of the Tree",
     "Ours is the greatest economy in the world. Every winter a challenger will try to take the star from us. Keep it for ten Christmases and it is ours for good.",
     "Stay the world's largest economy for 10 years.",
     """activation_description = {
	always = yes
}
immediate = {
	set_variable = { name = mca_crown_years value = 0 }
}
modifiers_while_active = {
	mca_star_on_top
}
outcome = {
	header = je_standard_completion_header
	effect_header = je_standard_on_completion_header
	color = "gold_positive"
	conclusion_desc = je_standard_completion_conclusion_desc
	trigger = {
		scope:journal_entry = { is_goal_complete = yes }
	}
	effect = {
		trigger_event = { id = mca_rival.3 popup = yes }
	}
}
outcome = {
	header = je_standard_failure_header
	effect_header = je_standard_on_failure_header
	color = "blue_negative"
	conclusion_desc = je_standard_failure_conclusion_desc
	trigger = {
		gdp_ranking > 1
	}
	effect = {
		trigger_event = { id = mca_rival.4 popup = yes }
	}
}
on_yearly_pulse = {
	effect = {
		if = {
			limit = { gdp_ranking = 1 }
			change_variable = { name = mca_crown_years add = 1 }
		}
	}
	random_events = {
		chance_to_happen = 50
		100 = mca_rival.10
		100 = mca_rival.11
		100 = mca_rival.13
		100 = mca_rival.14
		100 = mca_rival.15
		100 = mca_rival.18
		100 = mca_rival.19
		100 = mca_rival.20
		100 = mca_rival.22
		100 = mca_rival.24
		100 = mca_rival.25
		100 = mca_rival.26
	}
}
current_value = {
	value = root.var:mca_crown_years
}
goal_add_value = {
	value = 10
}
weight = 60
progressbar = yes""", icon="event_scales.dds", group="je_group_foreign_affairs")

m.L("je_mca_rival_tree_0", "The nation's tree is still bare. Overtake our rival to hang the first decoration.")
m.L("je_mca_rival_tree_1", 'Tinsel on the Tree: the first strand of tinsel, hung by Austin himself from a wobbling ladder in the capital square. It is a modest start, and everyone can see it.')
m.L("je_mca_rival_tree_2", "A Glass Bauble: blown in the capital's oldest glassworks, it catches the light of every lamp in the square. Children are lifted up to see their faces in it.")
m.L("je_mca_rival_tree_3", "The Candy Cane: striped red and white, and taller than Austin. The confectioners' guild made it, and has asked the police to stop people licking it.")
m.L("je_mca_rival_tree_4", 'The Silver Bell: cast from the coins of a thousand donors. It rings on Christmas Eve, and the sound carries across the whole capital.')
m.L("je_mca_rival_tree_5", "The Golden Angel: the crown of the nation's tree, gilded by the best craftsmen in the land. Austin says only one thing could be higher: the star itself.")

# ------------------------------------------------------------ choosing a rival
pick_next = """ordered_country = {
	limit = {
		NOT = { this = root }
		gdp_ranking < root.gdp_ranking
	}
	order_by = { value = gdp multiply = -1 }
	save_scope_as = mca_rival_next
}
ordered_country = {
	limit = { NOT = { this = root } }
	order_by = gdp
	save_scope_as = mca_rival_biggest
}
"""
pick_challenger = """ordered_country = {
	limit = { NOT = { this = root } }
	order_by = gdp
	save_scope_as = mca_rival_challenger
}
"""
m.L("mca_rival_crown_tt", "We are the world's largest economy. Keep the star on top of the tree for 10 years.")
m.event(1, "A Rival for Christmas",
        "", "\"Every Christmas tree needs something to reach for.\"",
        [dict(key="a", text="Pass them, then the next, then the next.",
              trigger="exists = scope:mca_rival_next", default=True,
              effect="set_variable = { name = mca_rival value = scope:mca_rival_next }\nremove_variable = mca_rival_bold\nadd_journal_entry = { type = je_mca_rival_climb }\nmca_cheer_5 = yes"),
         dict(key="b", text="Why climb one branch at a time? Challenge the biggest economy in the world.",
              trigger="exists = scope:mca_rival_biggest\nexists = scope:mca_rival_next\nNOT = { scope:mca_rival_biggest = scope:mca_rival_next }",
              effect="set_variable = { name = mca_rival value = scope:mca_rival_biggest }\nset_variable = mca_rival_bold\nadd_journal_entry = { type = je_mca_rival_climb }\nmca_cheer_10 = yes"),
         dict(key="c", text="Let them come. The star is ours.",
              trigger="NOT = { exists = scope:mca_rival_next }",
              effect="custom_tooltip = mca_rival_crown_tt\nif = { limit = { exists = scope:mca_rival_challenger } set_variable = { name = mca_rival value = scope:mca_rival_challenger } }\nadd_journal_entry = { type = je_mca_rival_crown }\nmca_cheer_10 = yes")],
        "europenorthamerica_capitalists_meeting", icon="event_scales.dds",
        trigger="is_player = yes\nNOT = { has_journal_entry = je_mca_rival_climb }\nNOT = { has_journal_entry = je_mca_rival_crown }",
        immediate="set_variable = mca_rival_started\n" + pick_next + pick_challenger,
        descs=[("exists = scope:mca_rival_next",
                "Austin has spread the latest economic reports beside the little Christmas tree he keeps on his desk all year, and drawn a ladder of the world's great economies. Ours is not at the top.\n\nThe next country above us is [SCOPE.sCountry('mca_rival_next').GetName]. The biggest economy in the world is [SCOPE.sCountry('mca_rival_biggest').GetName]. Austin wants a rival to beat this winter, and he has asked which one it should be. Pass our rival, and the nation will hang a new decoration on its Christmas tree."),
               (None,
                "Austin has spread the latest economic reports beside the little Christmas tree he keeps on his desk all year, and there is no country above us. Ours is the greatest economy in the world.\n\nThe nearest challenger is [SCOPE.sCountry('mca_rival_challenger').GetName], and it will try to take the star from the top of our tree. Keep it there for ten Christmases, and it is ours for good.")])

# ------------------------------------------------------------ overtaking
m.event(2, f"We Have Overtaken {R}!",
        f"The Treasury's winter report is in, and it is official: our economy is now larger than that of {R}. Church bells are ringing across [ROOT.GetCountry.GetName], and Austin has climbed a ladder in the capital square to hang a new decoration on the national Christmas tree himself.\n\nThe nation has now overtaken [ROOT.GetCountry.MakeScope.Var('mca_rival_rungs').GetValue|0] rivals. How should we mark the day?",
        "\"One branch higher.\"",
        [dict(text="Ring every bell in the country.", effect="add_modifier = { name = mca_rival_gloat months = 60 }\nmca_cheer_15 = yes"),
         dict(text=f"Send {R} a Christmas hamper and our compliments.",
              effect="add_modifier = { name = mca_rival_gracious months = 60 }\nif = { limit = { exists = scope:mca_rival } change_relations = { country = scope:mca_rival value = 30 } }\nmca_cheer_15 = yes")],
        "unspecific_military_parade", icon="event_scales.dds", portrait=False,
        trigger="is_player = yes",
        immediate=SAVE + """
if = { limit = { NOT = { has_variable = mca_rival_rungs } } set_variable = { name = mca_rival_rungs value = 0 } }
change_variable = { name = mca_rival_rungs add = 1 }
mca_rival_update_decoration = yes
if = {
	limit = { has_variable = mca_rival_bold }
	add_modifier = { name = mca_rival_bold_victory months = 240 }
}
""",
        after="remove_variable = mca_rival\nremove_variable = mca_rival_bold\ntrigger_event = { id = mca_rival.1 months = 6 popup = yes }")

m.event(3, "Ten Christmases on Top",
        "For ten Christmases running, no economy in the world has been greater than ours. The challengers have come and gone. The star on top of the national Christmas tree has been cast in gold and fixed there for good.\n\nAustin has been asked to make a speech. He says only: \"Next year, let us see if we can make it eleven.\"",
        "The star is ours.",
        [dict(text="The star stays where it is.", effect="add_modifier = { name = mca_ten_christmases_on_top }\nmca_cheer_25 = yes")],
        "unspecific_world_fair", icon="event_scales.dds", portrait=True,
        after="remove_variable = mca_rival")

m.mod("mca_star_lost", "The Star Has Fallen", "Another country has taken the star from the top of our tree. The nation is determined to take it back.",
      "modifier_statue_negative.dds", country_prestige_add=-10, building_throughput_add=0.02)
m.event(4, "The Star Has Fallen",
        "It happened in the depths of winter: another economy has grown larger than ours. The star on top of the national Christmas tree has been taken down, and the crowds in the capital watched in silence.\n\nAustin does not seem upset. He has already started drawing a new ladder.",
        "\"Every star can fall. Every star can be hung again.\"",
        [dict(text="We will take it back.", effect="add_modifier = { name = mca_star_lost months = 60 }")],
        "europenorthamerica_rich_and_poor", icon="event_scales.dds",
        after="remove_variable = mca_rival\ntrigger_event = { id = mca_rival.1 months = 6 popup = yes }")

m.event(5, "Our Rival Is Gone",
        "The country we had chosen as our rival no longer exists. Austin will choose a new rival.",
        "No rival, no race.",
        [dict(text="Find us a new rival.", effect="remove_variable = mca_rival")],
        "europenorthamerica_capitalists_meeting", icon="event_scales.dds",
        after="trigger_event = { id = mca_rival.1 months = 1 popup = yes }")

m.mod("mca_rival_gap", "Too Far Behind", "Twenty winters of trying, and our rival is still ahead. The nation is tired of the race.",
      "modifier_statue_negative.dds", country_legitimacy_base_add=-5)
m.event(6, "Twenty Winters Behind",
        f"For twenty years we have chased {R}, and it is still ahead of us. The newspapers have started making jokes about it. Austin wants to pick a rival we can actually catch.",
        "Not every race can be won. Some can be won later.",
        [dict(text="Choose a new rival.", effect="add_modifier = { name = mca_rival_gap months = 24 }")],
        "europenorthamerica_rich_and_poor", icon="event_scales.dds", immediate=SAVE,
        after="remove_variable = mca_rival\ntrigger_event = { id = mca_rival.1 months = 1 popup = yes }")

# ------------------------------------------------------------ winter rival events
def rmod(key, name, desc, icon="modifier_flag_positive.dds", **t):
    return m.mod(key, name, desc, icon, **t)

rmod("mca_rival_tariff_war", "The Coal-in-the-Stocking Tariffs", "We answered our rival's tariffs with our own. Trade suffers, but nobody calls us weak.",
     "modifier_coins_negative.dds", building_throughput_add=-0.01, country_prestige_add=10)
rmod("mca_rival_trade_deal", "A Winter Trade Deal", "We talked our rival out of its tariffs, at a price.", "modifier_documents_positive.dds", country_influence_add=10)
m.event(10, "Coal in Our Stocking",
        f"{R} has announced new tariffs on our goods, timed for the Christmas season. Our toy makers, distillers and clothiers will lose their best winter market. The newspapers call it coal in the nation's stocking.",
        "\"Two can play at that game.\"",
        [dict(text="Answer with tariffs of our own.", effect="add_modifier = { name = mca_rival_tariff_war months = 24 }\nchange_relations = { country = scope:mca_rival value = -20 }"),
         dict(text="Negotiate. Offer them something in return.", effect="add_treasury = mca_rival_small_cost\nadd_modifier = { name = mca_rival_trade_deal months = 24 }\nchange_relations = { country = scope:mca_rival value = 10 }"),
         dict(text="Our merchants will find other buyers.", effect="if = { limit = { exists = ig:ig_petty_bourgeoisie } ig:ig_petty_bourgeoisie = { add_modifier = { name = mca_ig_displeased months = 24 } } }\nadd_modifier = { name = mca_ledger_markets months = 12 }")],
        "europenorthamerica_capitalists_meeting", icon="event_trade.dds", trigger=REQ, immediate=SAVE, extra="cooldown = { months = 36 }")

rmod("mca_rival_kept_engineers", "We Kept Our Toymakers", "Our best engineers stayed home for higher winter wages.", "modifier_lightbulb_positive.dds", country_weekly_innovation_mult=0.05)
rmod("mca_rival_lost_engineers", "Our Toymakers Have Gone", "Our best engineers took our rival's offer and left for the winter.", "modifier_lightbulb_negative.dds", country_weekly_innovation_mult=-0.1)
rmod("mca_rival_stole_engineers", "Their Toymakers Came to Us", "We answered our rival by luring its engineers in turn.", "modifier_lightbulb_positive.dds", country_tech_spread_mult=0.15)
m.event(11, "The Toymakers Have Gone",
        f"{R} has offered our best engineers and inventors double wages to spend the winter in its workshops. Dozens have already packed their trunks. The ones still here are waiting to see what we offer.",
        "\"Talent goes where it is warm.\"",
        [dict(text="Match their offer.", effect="add_treasury = mca_rival_small_cost\nadd_modifier = { name = mca_rival_kept_engineers months = 36 }"),
         dict(text="Lure their engineers in return.", effect="add_modifier = { name = mca_rival_stole_engineers months = 36 }\nchange_relations = { country = scope:mca_rival value = -15 }"),
         dict(text="Let them go. We will train more.", effect="add_modifier = { name = mca_rival_lost_engineers months = 24 }")],
        "unspecific_gears_pistons", icon="event_industry.dds", trigger=REQ, immediate=SAVE, extra="cooldown = { months = 36 }")

rmod("mca_rival_arms_race", "The Nutcracker Arms Race", "We are matching our rival's winter rearmament battalion for battalion.", "modifier_rifle_positive.dds", unit_offense_mult=0.05, country_construction_add=-5)
rmod("mca_rival_alliance_talks", "Winter Alliance Talks", "Our diplomats are busy finding friends against our rival.", "modifier_documents_positive.dds", country_influence_add=20)
m.event(12, "The Nutcracker Arms Race",
        f"Our military attaché reports that {R} spent the winter building new barracks and drilling fresh regiments in the snow. Our generals want to match them. Our diplomats think there is a cheaper answer.",
        "\"Toy soldiers do not stay toys for long.\"",
        [dict(text="Match them regiment for regiment.", effect="add_modifier = { name = mca_rival_arms_race months = 24 }\nif = { limit = { exists = ig:ig_armed_forces } ig:ig_armed_forces = { add_modifier = { name = mca_ig_pleased months = 24 } } }"),
         dict(text="Find allies instead of soldiers.", effect="add_modifier = { name = mca_rival_alliance_talks months = 24 }"),
         dict(text="They are bluffing.", effect="if = { limit = { exists = ig:ig_armed_forces } ig:ig_armed_forces = { add_modifier = { name = mca_ig_displeased months = 24 } } }")],
        "unspecific_military_parade", icon="event_military.dds", trigger=REQ + "\nNOT = { has_war_with = var:mca_rival }", immediate=SAVE, extra="cooldown = { months = 48 }")

rmod("mca_rival_outdone_fair", "We Out-Did Their Christmas Fair", "Our winter exhibition was bigger, brighter and more talked about than our rival's.", "modifier_statue_positive.dds", country_prestige_add=20)
rmod("mca_rival_exhibitors", "Our Wares at Their Fair", "Our merchants sold well at our rival's Christmas fair.", "modifier_coins_positive.dds", building_throughput_add=0.02)
m.event(13, f"The Christmas Fair of {R}",
        f"{R} has announced the grandest Christmas fair the world has ever seen, with glass halls, electric lights and exhibitors from every continent. Invitations have arrived for our merchants. Austin has a different idea: hold a bigger one.",
        "\"Anything they can do, we can do with more tinsel.\"",
        [dict(text="Hold a bigger fair in our own capital.", effect="add_treasury = mca_rival_big_cost\nadd_modifier = { name = mca_rival_outdone_fair months = 60 }\nmca_cheer_10 = yes"),
         dict(text="Send our best exhibitors to theirs.", effect="add_modifier = { name = mca_rival_exhibitors months = 24 }\nchange_relations = { country = scope:mca_rival value = 15 }"),
         dict(text="Boycott it.", effect="change_relations = { country = scope:mca_rival value = -10 }\nmca_cheer_5 = yes")],
        "unspecific_world_fair", icon="event_trade.dds", trigger=REQ, immediate=SAVE, extra="cooldown = { months = 60 }")

rmod("mca_rival_spy_expelled", "The Spy at the Christmas Ball", "We caught our rival's spy and told the whole world about it.", "modifier_documents_positive.dds", country_legitimacy_base_add=5)
rmod("mca_rival_spy_turned", "Our Spy in Their Ministry", "The spy we caught now works for us.", "modifier_lightbulb_positive.dds", country_tech_research_speed_mult=0.05)
m.event(14, "A Spy at the Christmas Ball",
        f"During the Foreign Ministry's Christmas ball, a waiter was caught copying papers from an attaché's coat. Under questioning, he admitted he works for {R}.",
        "\"Even spies like mince pies.\"",
        [dict(text="Expel him, publicly.", effect="add_modifier = { name = mca_rival_spy_expelled months = 12 }\nchange_relations = { country = scope:mca_rival value = -25 }"),
         dict(text="Turn him. He works for us now.", effect="add_modifier = { name = mca_rival_spy_turned months = 24 }"),
         dict(text="Send him home quietly, with a Christmas card.", effect="change_relations = { country = scope:mca_rival value = 15 }")],
        "southamerica_aristocrats", icon="event_newspaper.dds", trigger=REQ, immediate=SAVE, extra="cooldown = { months = 48 }")

rmod("mca_rival_snub_answered", "We Demanded an Apology", "Our rival's snub at the Winter Ball was answered firmly.", "modifier_flag_positive.dds", country_prestige_add=10)
rmod("mca_rival_snub_laughed", "We Laughed It Off", "Our ambassador's good humor after the snub made friends all over the capital.", "modifier_flag_positive.dds", country_influence_add=10)
m.event(15, "A Snub at the Winter Ball",
        f"At the great Winter Ball, the ambassador of {R} turned his back on ours in front of the whole diplomatic corps. The story is in every newspaper by morning.",
        "\"He did not even say Merry Christmas.\"",
        [dict(text="Demand an apology.", effect="add_modifier = { name = mca_rival_snub_answered months = 24 }\nchange_relations = { country = scope:mca_rival value = -10 }"),
         dict(text="Laugh it off and dance with everyone else.", effect="add_modifier = { name = mca_rival_snub_laughed months = 24 }\nmca_cheer_5 = yes")],
        "middleeast_upperclass_party", icon="event_newspaper.dds", trigger=REQ, immediate=SAVE, extra="cooldown = { months = 36 }")

rmod("mca_rival_border_guard", "Frost on the Border", "Our border garrisons are on winter alert.", "modifier_rifle_positive.dds", unit_defense_mult=0.05)
m.event(16, "Frost on the Border",
        f"A patrol from {R} crossed the frozen river on our border in a snowstorm and was stopped by our guards. Both sides say the other fired first. Nobody was killed, but both capitals are angry.",
        "\"The river freezes every winter. So does the diplomacy.\"",
        [dict(text="Reinforce the border.", effect="add_modifier = { name = mca_rival_border_guard months = 24 }\nchange_relations = { country = scope:mca_rival value = -15 }"),
         dict(text="Propose a joint commission to mark the border.", effect="change_relations = { country = scope:mca_rival value = 20 }")],
        "middleeast_battlefield_trenches", icon="event_military.dds", trigger=REQ + "\nis_adjacent_to_country = var:mca_rival\nNOT = { has_war_with = var:mca_rival }\nNOT = { mca_warm_christmas = yes }", immediate=SAVE, extra="cooldown = { months = 48 }")

rmod("mca_rival_truce", "A Christmas Truce with Our Rival", "For one night the war with our rival stopped, and both armies sang carols.", "modifier_flag_positive.dds", country_war_support_casualties_mult=-0.1, country_prestige_add=10)
rmod("mca_rival_winter_offensive", "The Winter Offensive", "We attacked through the snow while our rival celebrated.", "modifier_rifle_positive.dds", unit_offense_mult=0.1)
m.event(17, "The Christmas Truce Offer",
        f"A white flag has come across the front line with a letter from the commanders of {R}. They propose a truce for Christmas Eve and Christmas Day: no shots fired, carols in no man's land, and an exchange of the wounded.",
        "Silent night on the front line.",
        [dict(text="Accept. It is Christmas.", effect="add_modifier = { name = mca_rival_truce months = 6 }\nchange_relations = { country = scope:mca_rival value = 15 }\nmca_cheer_10 = yes"),
         dict(text="Attack while they sing.", effect="add_modifier = { name = mca_rival_winter_offensive months = 6 }\nmca_cheer_minus_10 = yes")],
        "middleeast_battlefield_trenches", icon="event_military.dds", trigger=REQ + "\nhas_war_with = var:mca_rival", immediate=SAVE, extra="cooldown = { months = 12 }")

rmod("mca_rival_investment", "Rival Money in Our Factories", "Investors from our rival are building factories here. They are good for business and bad for pride.", "modifier_coins_positive.dds", building_throughput_add=0.03, country_prestige_add=-5)
rmod("mca_rival_investment_blocked", "Not for Sale", "We turned away our rival's investors.", "modifier_flag_positive.dds", country_prestige_add=10)
m.event(18, "Gifts from a Rival",
        f"Bankers from {R} have arrived with a Christmas offer: money to build new factories in our country. Our industrialists are delighted. Our generals and patriots are horrified.",
        "\"Beware of rivals bearing gifts.\"",
        [dict(text="Take the money. A factory is a factory.", effect="add_modifier = { name = mca_rival_investment months = 60 }\nif = { limit = { exists = ig:ig_industrialists } ig:ig_industrialists = { add_modifier = { name = mca_ig_pleased months = 24 } } }\nif = { limit = { exists = ig:ig_armed_forces } ig:ig_armed_forces = { add_modifier = { name = mca_ig_displeased months = 24 } } }"),
         dict(text="Our country is not for sale.", effect="add_modifier = { name = mca_rival_investment_blocked months = 36 }\nif = { limit = { exists = ig:ig_industrialists } ig:ig_industrialists = { add_modifier = { name = mca_ig_displeased months = 24 } } }")],
        "southamerica_factory_opening", icon="event_industry.dds", trigger=REQ + "\nNOT = { has_war_with = var:mca_rival }", immediate=SAVE, extra="cooldown = { months = 48 }")

rmod("mca_rival_protected", "Protected for Christmas", "We shielded our makers from our rival's cheap winter goods.", "modifier_coins_positive.dds", building_throughput_add=0.01)
rmod("mca_rival_cheap_goods", "Cheap Presents for Everyone", "Our rival's cheap goods filled every stocking this year.", "modifier_coins_positive.dds", state_standard_of_living_add=0.5)
m.event(19, "The Winter Price War",
        f"Merchants from {R} have flooded our shops with cheap toys, clothes and furniture just before Christmas, selling below cost. Families are thrilled. Our own makers say they will be ruined by spring.",
        "\"A bargain for the shopper is a disaster for the workshop.\"",
        [dict(text="Protect our makers.", effect="add_modifier = { name = mca_rival_protected months = 24 }\nif = { limit = { exists = ig:ig_petty_bourgeoisie } ig:ig_petty_bourgeoisie = { add_modifier = { name = mca_ig_pleased months = 24 } } }\nchange_relations = { country = scope:mca_rival value = -10 }"),
         dict(text="Let families enjoy the bargains.", effect="add_modifier = { name = mca_rival_cheap_goods months = 12 }\nif = { limit = { exists = ig:ig_industrialists } ig:ig_industrialists = { add_modifier = { name = mca_ig_displeased months = 24 } } }")],
        "asia_farmers_market", icon="event_trade.dds", trigger=REQ, immediate=SAVE, extra="cooldown = { months = 36 }")

# ------------------------------------------------------------ pushbacks that scale with the rival's strength
# Each has a normal version and a harder one when the rival's economy is more than
# half again the size of ours (mca_rival_ratio below 67).
GIANT = "mca_rival_ratio < 67"
IGL = lambda ig, kind="pleased", mo=24: f"if = {{ limit = {{ exists = ig:{ig} }} ig:{ig} = {{ add_modifier = {{ name = mca_ig_{kind} months = {mo} }} }} }}"
def scaled(eid, title, normal, giant, flavor, opts, video, icon, cooldown, trig=""):
    m.event(eid, title, "", flavor, opts, video, icon=icon, trigger=REQ + trig, immediate=SAVE,
            extra=f"cooldown = {{ months = {cooldown} }}",
            descs=[(GIANT, giant), (None, normal)])

def tier(small, big):
    """Adds the small modifier, or the big one against a much stronger rival."""
    return (f"if = {{ limit = {{ {GIANT} }} add_modifier = {{ name = {big} months = 24 }} }}\n"
            f"else = {{ add_modifier = {{ name = {small} months = 24 }} }}")

rmod("mca_rival_bonds_small", "Our Bonds Under Pressure", "Our rival's banks sold off our government bonds, and borrowing has become dearer.", "modifier_coins_negative.dds", building_throughput_add=-0.01)
rmod("mca_rival_bonds_big", "A Run on Our Bonds", "The great banks of our far richer rival dumped our bonds all at once.", "modifier_coins_negative.dds", building_throughput_add=-0.02, country_legitimacy_base_add=-3)
rmod("mca_rival_bonds_defended", "The Christmas Bond Drive", "Our own people bought the bonds our rival dumped.", "modifier_flag_positive.dds", country_legitimacy_base_add=5)
scaled(20, "The Christmas Bond Sale",
       f"Just before Christmas, banks in {R} sold off our government bonds in a single morning. Interest rates have jumped, and our treasury is asking for help before the New Year's payments fall due.",
       f"The great banks of {R} are many times larger than ours, and just before Christmas they dumped every one of our government bonds they held. The bond market has collapsed, interest rates have doubled, and the newspapers say our rival is trying to buy our economy cheaply.",
       "\"Money has no Christmas spirit.\"",
       [dict(text="Prop up the bond market with the treasury.", effect="add_treasury = mca_rival_big_cost"),
        dict(text="Ask the people to buy Christmas bonds.", effect="add_modifier = { name = mca_rival_bonds_defended months = 24 }\n" + tier("mca_rival_bonds_small", "mca_rival_bonds_big").replace("months = 24", "months = 12")),
        dict(text="Ride it out.", effect=tier("mca_rival_bonds_small", "mca_rival_bonds_big"))],
       "europenorthamerica_capitalists_meeting", "event_trade.dds", 48)

rmod("mca_rival_isolated_small", "A Cold Shoulder Abroad", "Our rival has turned some of our friends against us.", "modifier_documents_negative.dds", country_influence_add=-10)
rmod("mca_rival_isolated_big", "Left Out in the Cold", "Our far greater rival has rallied half the world's diplomats against us.", "modifier_documents_negative.dds", country_influence_add=-25)
rmod("mca_rival_counter_coalition", "Our Own Christmas Coalition", "We answered our rival's coalition with friends of our own.", "modifier_documents_positive.dds", country_influence_add=15)
scaled(21, "The Christmas Coalition",
       f"At a Christmas conference in its capital, {R} has been quietly asking other governments to keep their distance from us. A few have listened.",
       f"{R} has used its enormous wealth to host a Christmas conference of the great powers, and we were not invited. Our ambassadors report that one government after another is cooling toward us.",
       "\"Being left off a guest list is a message in itself.\"",
       [dict(text="Build a coalition of our own.", effect="add_modifier = { name = mca_rival_counter_coalition months = 24 }\nadd_treasury = mca_rival_small_cost"),
        dict(text="Send Austin to charm the doubters.", effect="mca_cheer_5 = yes\n" + tier("mca_rival_isolated_small", "mca_rival_isolated_big").replace("months = 24", "months = 12")),
        dict(text="We do not need their friends.", effect=tier("mca_rival_isolated_small", "mca_rival_isolated_big"))],
       "africa_diplomats_negotiating", "event_newspaper.dds", 48, "\nNOT = { has_war_with = var:mca_rival }")

rmod("mca_rival_agitators_small", "Rival Agitators", "Agents paid by our rival are stirring up our workers.", "modifier_fist_negative.dds", country_legitimacy_base_add=-5)
rmod("mca_rival_agitators_big", "A Rival-Funded Strike Wave", "Our much richer rival is paying for strikes across the country.", "modifier_fist_negative.dds", country_legitimacy_base_add=-10, building_throughput_add=-0.01)
rmod("mca_rival_agitators_exposed", "The Agitators Exposed", "We proved our rival paid for the Christmas strikes, and the nation rallied.", "modifier_flag_positive.dds", country_legitimacy_base_add=5)
scaled(22, "Strikes for Christmas",
       f"A wave of Christmas strikes has broken out in our factories, and the police say the organizers have been paid with money from {R}.",
       f"Strikes have spread through every industrial town in the country, and the money behind them comes from {R}, which can afford to pay for them far longer than we can afford to lose the output.",
       "\"Somebody is paying for all these banners.\"",
       [dict(text="Expose the money behind the strikes.", effect="add_modifier = { name = mca_rival_agitators_exposed months = 24 }\nchange_relations = { country = scope:mca_rival value = -20 }"),
        dict(text="Meet the workers' demands and end the strikes.", effect="add_treasury = mca_rival_small_cost\n" + IGL("ig_trade_unions")),
        dict(text="Ignore it. It will pass.", effect=tier("mca_rival_agitators_small", "mca_rival_agitators_big"))],
       "asia_union_leader", "event_protest.dds", 48)

rmod("mca_rival_brain_drain_small", "Emigration to Our Rival", "Families are leaving for our rival's cities, where the wages are higher.", "modifier_coins_negative.dds", state_migration_pull_mult=-0.1)
rmod("mca_rival_brain_drain_big", "The Great Emigration", "Our far richer rival is drawing our people away by the thousand.", "modifier_coins_negative.dds", state_migration_pull_mult=-0.2, country_weekly_innovation_mult=-0.05)
rmod("mca_rival_homecoming", "Home for Christmas", "Our homecoming campaign is bringing emigrants back.", "modifier_flag_positive.dds", state_migration_pull_mult=0.1)
scaled(23, "The Lights of Their Cities",
       f"Every Christmas, newspapers in {R} print pictures of their brightly lit cities and their high factory wages. This year, more of our young people than ever have packed their bags to follow.",
       f"The cities of {R} are far richer than ours, and this Christmas the trains to the border are full. Shipping agents in every port are selling one-way tickets, and our best engineers are among the passengers.",
       "\"The grass is always greener, and the tinsel is always brighter.\"",
       [dict(text="Launch a Home for Christmas campaign.", effect="add_treasury = mca_rival_small_cost\nadd_modifier = { name = mca_rival_homecoming months = 36 }"),
        dict(text="Let them go. They will send money home.", effect=tier("mca_rival_brain_drain_small", "mca_rival_brain_drain_big"))],
       "asia_poor_people_moving", "event_default.dds", 48)


# ------------------------------------------------------------ pushbacks that depend on the kind of rival
MIL = "\nvar:mca_rival = { army_size > root.army_size }"
TRADE = "\nvar:mca_rival = {\n\tOR = {\n\t\thas_law = law_type:law_free_trade\n\t\tnavy_size > root.navy_size\n\t}\n}"
COLONIAL = "\nvar:mca_rival = { any_scope_state = { count >= 3 is_incorporated = no } }"
rmod("mca_rival_maneuvers_answered", "Our Own Winter Maneuvers", "We answered our rival's war games with our own.", "modifier_rifle_positive.dds", country_prestige_add=10, unit_morale_recovery_mult=0.05)
rmod("mca_rival_maneuvers_ignored", "Nervous at the Border", "Our rival's armies held their winter maneuvers on our doorstep, and our people are uneasy.", "modifier_rifle_negative.dds", country_legitimacy_base_add=-3)
m.event(24, "Winter Maneuvers at the Border",
        f"The army of {R} is larger than ours, and this Christmas it is reminding us. Whole divisions are holding winter maneuvers within sight of our border posts, and their campfires can be seen from our villages at night. Their newspapers call it a Christmas parade.",
        "\"Funny sort of parade. They brought the artillery.\"",
        [dict(text="Hold winter maneuvers of our own.", effect="add_treasury = mca_rival_small_cost\nadd_modifier = { name = mca_rival_maneuvers_answered months = 24 }\n" + IGL("ig_armed_forces")),
         dict(text="Send Austin to the border with Christmas pudding for both sides.", effect="mca_cheer_10 = yes\nchange_relations = { country = scope:mca_rival value = 15 }"),
         dict(text="Ignore it.", effect="add_modifier = { name = mca_rival_maneuvers_ignored months = 12 }")],
        "europenorthamerica_before_the_battle", icon="event_military.dds", trigger=REQ + MIL + "\nNOT = { has_war_with = var:mca_rival }", immediate=SAVE, extra="cooldown = { months = 48 }")

rmod("mca_rival_shipping_own", "Our Own Christmas Fleet", "We chartered ships of our own to carry the Christmas trade.", "modifier_coins_positive.dds", country_influence_add=5)
rmod("mca_rival_shipping_squeezed", "The Christmas Freight Squeeze", "Our rival's shipping lines are charging us double to carry our goods.", "modifier_coins_negative.dds", building_throughput_add=-0.01)
m.event(25, "The Christmas Freight Squeeze",
        f"The merchant houses of {R} carry a great share of the world's trade, and this December their shipping lines have doubled their rates on any cargo bound for our ports. Our Christmas imports are stuck on foreign docks, and our exports are waiting in warehouses.",
        "\"Whoever owns the ships owns the Christmas presents.\"",
        [dict(text="Charter ships of our own, whatever it costs.", effect="add_treasury = mca_rival_big_cost\nadd_modifier = { name = mca_rival_shipping_own months = 24 }"),
         dict(text="Pay their rates this year.", effect="add_modifier = { name = mca_rival_shipping_squeezed months = 12 }"),
         dict(text="Make a deal with their merchants.", effect="add_treasury = mca_rival_small_cost\nchange_relations = { country = scope:mca_rival value = 10 }\n" + IGL("ig_petty_bourgeoisie", "pleased", 12))],
        "unspecific_steam_ship", icon="event_trade.dds", trigger=REQ + TRADE, immediate=SAVE, extra="cooldown = { months = 48 }")

rmod("mca_rival_spice_own", "Spices from New Suppliers", "We found other suppliers for the Christmas spices and sugar.", "modifier_coins_positive.dds", country_influence_add=10)
rmod("mca_rival_spice_squeezed", "A Christmas Without Spice", "Our rival's colonial companies cut off the cinnamon, cloves and sugar, and our Christmas baking suffers.", "modifier_coins_negative.dds", state_standard_of_living_add=-0.5)
m.event(26, "The Spice and Sugar Squeeze",
        f"The cinnamon, the cloves, the sugar and the oranges on our Christmas tables come from plantations that {R} controls overseas, and this winter its colonial companies have stopped selling them to us. Our bakers have no spice for the gingerbread, and the price of sugar has tripled.\n\nAustin notes, quietly, that nobody asked the people who grow the spice about any of this either.",
        "\"No cinnamon, no Christmas.\"",
        [dict(text="Find new suppliers who trade fairly.", effect="add_treasury = mca_rival_small_cost\nadd_modifier = { name = mca_rival_spice_own months = 24 }"),
         dict(text="A plain Christmas this year: bake with honey.", effect="add_modifier = { name = mca_rival_spice_squeezed months = 12 }\nmca_cheer_5 = yes"),
         dict(text="Protest to their government.", effect="change_relations = { country = scope:mca_rival value = -15 }\nadd_modifier = { name = mca_rival_spice_squeezed months = 12 }")],
        "asia_westerners_arriving", icon="event_trade.dds", trigger=REQ + COLONIAL, immediate=SAVE, extra="cooldown = { months = 48 }")
