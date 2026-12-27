"""Christmas sagas: longer stories for later campaigns, and Christmases the rest of the mod skips.

- The Long Road Back: a three-Christmas arc after we lose a war.
- The Frost King: Cornelius Frostwick, a financier who wants to own Christmas,
  in a four-Christmas arc for campaigns that have outlived Baron Humbug.
- The Chronicle of Austin's Christmases: after any of Austin's storylines ends,
  an epilogue that reads back the campaign (wars, laws, the economy, Humbug)
  and offers dedications only that history has earned.
- The Lean Years: the Christmas Ledger's band for three flat or shrinking years.
- Christmases under another flag, in the territories we rule, and in the far north.
"""
from mcalib import Module

m = Module("mca_saga", "mca_saga")

def ig(name, kind="pleased", mo=24):
    return f"if = {{ limit = {{ exists = ig:{name} }} ig:{name} = {{ add_modifier = {{ name = mca_ig_{kind} months = {mo} }} }} }}"

m.values.append("""mca_saga_cost_half = {
	value = gdp
	multiply = -0.005
}
mca_saga_cost_one = {
	value = gdp
	multiply = -0.01
}
mca_saga_gain_half = {
	value = gdp
	multiply = 0.005
}
mca_saga_gain_one = {
	value = gdp
	multiply = 0.01
}
""")

m.triggers.append("""# A capital in the far north, where December means the polar night or frozen rivers
mca_polar_christmas = {
	exists = capital
	capital = {
		OR = {
			region = sr:region_baltic
			region = sr:region_baltic_states
			region = sr:region_russia
			region = sr:region_canada
			region = sr:region_east_siberia
		}
	}
}

# Laws a reforming government can be proud of
mca_saga_reform_laws = {
	OR = {
		has_law = law_type:law_universal_suffrage
		has_law = law_type:law_womens_suffrage
		has_law = law_type:law_worker_protections
		has_law = law_type:law_compulsory_primary_school
	}
}
""")

# ------------------------------------------------------------ hidden: war goals and the December dispatcher
# Root is the country that enforced the war goal and scope:target the country it was
# enforced on (the game's own on-action doc). Older mod code assumed a scope:actor too,
# so it is used when present. This runs for every country, so a player who loses is seen.
m.event(1, "", "", "", [], "", hidden=True,
        trigger="exists = scope:target",
        immediate="""if = { limit = { exists = scope:actor } scope:actor = { save_scope_as = mca_winner } }
else = { save_scope_as = mca_winner }
if = {
	limit = { scope:mca_winner = { is_player = yes } }
	scope:mca_winner = {
		if = { limit = { NOT = { has_variable = mca_wars_won } } set_variable = { name = mca_wars_won value = 0 } }
		change_variable = { name = mca_wars_won add = 1 }
	}
}
if = {
	limit = {
		scope:target = {
			is_player = yes
			NOT = { this = scope:mca_winner }
		}
	}
	scope:target = {
		if = { limit = { NOT = { has_variable = mca_wars_lost } } set_variable = { name = mca_wars_lost value = 0 } }
		change_variable = { name = mca_wars_lost add = 1 }
		if = { limit = { NOT = { has_variable = mca_wars_won } } set_variable = { name = mca_wars_won value = 0 } }
		set_variable = { name = mca_last_victor value = scope:mca_winner }
		if = {
			limit = { NOT = { has_variable = mca_road_stage } NOT = { has_variable = mca_road_cooldown } }
			set_variable = { name = mca_road_stage value = 1 }
			set_variable = { name = mca_road_victor value = scope:mca_winner }
			set_variable = { name = mca_road_wins value = var:mca_wars_won }
		}
		trigger_event = { id = mca_world.32 days = 2 popup = yes }
	}
}""")
m.on_actions.append("""# Any war goal enforced anywhere: counts the player's wins and losses, starts the Long
# Road Back and Austin's reaction after a defeat. Hooked straight onto on_wargoal_enforced.
mca_saga_wargoal_enforced = {
	events = {
		mca_saga.1
	}
}
""")

m.event(2, "", "", "", [], "", hidden=True, trigger="is_player = yes",
        immediate="""# The Long Road Back: one stage each Christmas
if = {
	limit = { has_variable = mca_road_stage }
	if = { limit = { var:mca_road_stage = 1 } trigger_event = { id = mca_saga.10 days = 8 popup = yes } }
	else_if = { limit = { var:mca_road_stage = 2 } trigger_event = { id = mca_saga.11 days = 8 popup = yes } }
	else = { trigger_event = { id = mca_saga.12 days = 8 popup = yes } }
}
# The Chronicle, for a storyline that ended before the Chronicle existed (older saves)
if = { limit = { has_variable = mca_path_done NOT = { has_variable = mca_chronicle_done } } trigger_event = { id = mca_saga.40 days = 20 popup = yes } }
# The Frost King: for campaigns that have outlived Baron Humbug
if = {
	limit = {
		NOT = { has_variable = mca_frost_done }
		var:mca_christmases >= 8
		OR = {
			has_variable = mca_humbug_done
			var:mca_christmases >= 14
		}
	}
	if = { limit = { NOT = { has_variable = mca_frost_stage } } trigger_event = { id = mca_saga.20 days = 13 popup = yes } }
	else_if = { limit = { var:mca_frost_stage = 1 } trigger_event = { id = mca_saga.21 days = 13 popup = yes } }
	else_if = { limit = { var:mca_frost_stage = 2 } trigger_event = { id = mca_saga.22 days = 13 popup = yes } }
	else = { trigger_event = { id = mca_saga.23 days = 13 popup = yes } }
}
# (The far north's events now share the festive slot on day 3 of the December event.)
# Under another flag, and in the territories we rule
if = { limit = { is_subject = yes } random = { chance = 40 trigger_event = { id = mca_saga.60 days = 19 popup = yes } } }
if = { limit = { any_scope_state = { is_incorporated = no } } random = { chance = 35 trigger_event = { id = mca_saga.61 days = 19 popup = yes } } }""")

# ------------------------------------------------------------ The Long Road Back (after a defeat)
V = "[SCOPE.sCountry('mca_road_victor').GetName]"
SAVE_V = "if = { limit = { exists = var:mca_road_victor } var:mca_road_victor = { save_scope_as = mca_road_victor } }"
HAS_V = "exists = scope:mca_road_victor"

m.mod("mca_road_rebuild", "The Long Road Back: Rebuilding", "After the defeat, the nation chose to rebuild before anything else.", "modifier_gear_positive.dds", country_construction_add=10)
m.mod("mca_road_remember", "The Long Road Back: We Remember", "Every town has a wreath for the soldiers who did not come home.", "modifier_flag_positive.dds", country_legitimacy_base_add=5, country_war_support_battles_increase_mult=0.05)
m.mod("mca_road_reconcile", "The Long Road Back: A Letter Across the Border", "We sent our old enemy a Christmas letter instead of a threat.", "modifier_documents_positive.dds", country_influence_add=10, country_infamy_decay_mult=0.15)
m.event(10, "The First Christmas After the War",
        "",
        "\"The war is over. The empty chairs are not.\"",
        [dict(text="Rebuild first. Everything else can wait.", effect="set_variable = { name = mca_road_path value = 1 }\nadd_modifier = { name = mca_road_rebuild months = 24 }\n" + ig("ig_industrialists")),
         dict(text="Remember them. A wreath in every town square.", effect="set_variable = { name = mca_road_path value = 2 }\nadd_modifier = { name = mca_road_remember months = 24 }\n" + ig("ig_armed_forces")),
         dict(text="Send a Christmas letter across the border.", effect="set_variable = { name = mca_road_path value = 3 }\nadd_modifier = { name = mca_road_reconcile months = 24 }\nif = { limit = { " + HAS_V + " } change_relations = { country = scope:mca_road_victor value = 25 } }\n" + ig("ig_armed_forces", "displeased"))],
        "middleeast_battlefield_trenches", icon="event_military.dds", portrait=True,
        trigger="is_player = yes\nhas_variable = mca_road_stage", immediate=SAVE_V,
        descs=[(HAS_V, f"It is the first Christmas since the peace with {V}, and it is a quiet one. The soldiers are home, the ones who came back. In the capital's railway stations, families from the provinces we gave up are sleeping on their trunks, carrying their own Christmas ornaments wrapped in newspaper.\n\nAustin has spent the week visiting them. He says the country has to choose what this Christmas is for."),
               (None, "It is the first Christmas since the lost war, and it is a quiet one. The soldiers are home, the ones who came back. In the capital's railway stations, families from the provinces we gave up are sleeping on their trunks, carrying their own Christmas ornaments wrapped in newspaper.\n\nAustin has spent the week visiting them. He says the country has to choose what this Christmas is for.")],
        after="set_variable = { name = mca_road_stage value = 2 }")

m.mod("mca_road_exiles_welcome", "The Exiles' Christmas", "The families who left the lost provinces were given homes and work, and they brought their own customs with them.", "modifier_flag_positive.dds", state_migration_pull_mult=0.1, country_weekly_innovation_mult=0.03)
m.mod("mca_road_empty_seat", "A Seat for the Lost Provinces", "At every Christmas dinner, one seat is laid for the provinces we lost.", "modifier_statue_positive.dds", country_prestige_add=15, country_legitimacy_base_add=3)
m.event(11, "The Exiles' Christmas",
        "",
        "\"They carried their Christmas with them, in a suitcase.\"",
        [dict(text="Give the exile families homes and work.", effect="add_treasury = mca_saga_cost_half\nadd_modifier = { name = mca_road_exiles_welcome months = 36 }\nmca_cheer_10 = yes"),
         dict(text="Lay a seat at every table for the lost provinces.", effect="add_modifier = { name = mca_road_empty_seat months = 36 }\nif = { limit = { " + HAS_V + " } change_relations = { country = scope:mca_road_victor value = -15 } }"),
         dict(text="Ask the exiles to teach the capital their carols.", effect="mca_cheer_15 = yes\n" + ig("ig_intelligentsia"))],
        "asia_poor_people_moving", icon="event_default.dds",
        trigger="is_player = yes\nhas_variable = mca_road_stage", immediate=SAVE_V,
        descs=[("has_variable = mca_road_path\nvar:mca_road_path = 1", "A year of building has changed the capital. New workshops stand where the barracks were, and many of their workers are exiles from the provinces we lost. This December they have put up their own Christmas market: carved wooden stars, a carol nobody in the capital knows, and a kind of honey cake from home.\n\nAustin bought one of everything and asks what the nation owes these families."),
               ("has_variable = mca_road_path\nvar:mca_road_path = 2", "A year after the wreaths went up, the exiles from the lost provinces have held their own memorial: a candle in every window for the towns they left. Many of the candles are in the poorest streets of the capital.\n\nAustin lit one in the palace window and asks what the nation owes these families."),
               (None, "A year after our Christmas letter across the border, the exiles from the lost provinces are still among us. This December they have put up their own Christmas market: carved wooden stars, a carol nobody in the capital knows, and a kind of honey cake from home. Some have even had letters from relatives who stayed.\n\nAustin bought one of everything and asks what the nation owes these families.")],
        after="set_variable = { name = mca_road_stage value = 3 }")

# The ending depends on what the nation has done since the defeat
m.mod("mca_road_end_rebuilt", "The Nation Rebuilt", "Three Christmases after the defeat, we are richer than we were before the war.", "modifier_gear_positive.dds", country_construction_add=10, country_legitimacy_base_add=5)
m.mod("mca_road_end_peace", "The Christmas Peace", "The old enemy is a neighbor again. Christmas cards cross the border in both directions.", "modifier_documents_positive.dds", country_influence_add=20, country_improve_relations_speed_mult=0.2)
m.mod("mca_road_end_score", "The Score Is Settled", "We have won our own victories since the defeat, and the nation stands tall again.", "modifier_rifle_positive.dds", country_prestige_add=25, unit_morale_recovery_mult=0.1)
m.mod("mca_road_end_healing", "Still Healing", "The wounds of the war have not closed, but the nation has learned to carry them.", "modifier_flag_positive.dds", country_legitimacy_base_add=5)
WON_SINCE = "has_variable = mca_wars_won\nhas_variable = mca_road_wins\nvar:mca_wars_won > var:mca_road_wins"
REBUILT = "has_variable = mca_growth_streak\nvar:mca_growth_streak >= 2"
PEACE = "has_variable = mca_road_path\nvar:mca_road_path = 3\nis_at_war = no"
m.event(12, "Home for Christmas",
        "",
        "\"The road back was long. It was ours.\"",
        [dict(text="We rebuilt, and we did it ourselves.", trigger=REBUILT, effect="set_variable = mca_road_ended\nadd_modifier = { name = mca_road_end_rebuilt months = 120 }\nmca_cheer_15 = yes"),
         dict(text="The war is over on both sides of the border.", trigger=PEACE, effect="set_variable = mca_road_ended\nadd_modifier = { name = mca_road_end_peace months = 120 }\nmca_cheer_15 = yes"),
         dict(text="We have won our own victories since then.", trigger=WON_SINCE, effect="set_variable = mca_road_ended\nadd_modifier = { name = mca_road_end_score months = 120 }\nmca_cheer_10 = yes"),
         dict(default=True, text="We are still healing, and that is all right.", effect="set_variable = mca_road_ended\nadd_modifier = { name = mca_road_end_healing months = 60 }\nmca_cheer_10 = yes")],
        "unspecific_world_fair", icon="event_default.dds", portrait=True,
        trigger="is_player = yes\nhas_variable = mca_road_stage", immediate=SAVE_V, album=("option", "end"),
        descs=[(REBUILT, "Three Christmases after the defeat, the Treasury reports that the economy is bigger than it was before the war. The new workshops are busy, the exiles have work, and this year the soldiers who came home are marching in the Christmas parade instead of standing in the bread queues.\n\nAustin says the nation has come home at last, and asks how it should remember the road."),
               (PEACE, "Three Christmases after the defeat, a crate has arrived at the palace from the old enemy: a Christmas tree from their mountains, with a card signed by their own war veterans. Our veterans have sent one back.\n\nAustin says the nation has come home at last, and asks how it should remember the road."),
               (WON_SINCE, "Three Christmases after the defeat, the newspapers are full of our own victories. The flags that came down after the war are flying again, and the soldiers in this year's Christmas parade are wearing new medals.\n\nAustin says the nation has come home at last, and asks how it should remember the road."),
               (None, "Three Christmases after the defeat, the nation is not what it was. Some of the empty chairs are still empty, and some of the exiles still keep their trunks packed. But the capital lit its Christmas tree on time, and the crowd was bigger than last year.\n\nAustin says some roads take longer, and asks how the nation should remember this one.")],
        after="remove_variable = mca_road_stage\nremove_variable = mca_road_path\nremove_variable = mca_road_victor\nremove_variable = mca_road_wins\nset_variable = { name = mca_road_cooldown days = 3650 }")

# ------------------------------------------------------------ The Frost King (a second villain)
F = "Cornelius Frostwick"
m.mod("mca_frost_investment", "Frostwick's Christmas Money", "Cornelius Frostwick owns half the toy factories, and they have never been busier.", "modifier_coins_positive.dds", building_throughput_add=0.01)
m.mod("mca_frost_coops", "The Christmas Cooperatives", "Toy makers and confectioners have formed cooperatives so that no one man can buy them all.", "modifier_documents_positive.dds", state_standard_of_living_add=0.5)
m.event(20, "The Frost King",
        f"A new name is on every toy box in [ROOT.GetCountry.GetName]: {F}, the financier the newspapers call the Frost King. This autumn he bought the largest toy factory in the country, then the second largest, then three confectioners and the company that makes the capital's Christmas lights.\n\nUnlike Baron Humbug, Frostwick loves Christmas. He loves it the way a fox loves a henhouse. \"I don't want to cancel Christmas,\" he told a reporter. \"I want to own it.\"",
        "\"Every Christmas needs a sponsor.\"",
        [dict(text="Welcome his money. The factories are busy.", effect="set_variable = { name = mca_frost_score value = 0 }\nadd_modifier = { name = mca_frost_investment months = 24 }\n" + ig("ig_industrialists")),
         dict(text="Tax his purchases.", effect="set_variable = { name = mca_frost_score value = 1 }\nadd_treasury = mca_saga_gain_half\n" + ig("ig_industrialists", "displeased")),
         dict(text="Help the small makers form cooperatives.", effect="set_variable = { name = mca_frost_score value = 2 }\nadd_treasury = mca_saga_cost_half\nadd_modifier = { name = mca_frost_coops months = 36 }\n" + ig("ig_petty_bourgeoisie"))],
        "europenorthamerica_capitalists_meeting", icon="event_trade.dds",
        trigger="is_player = yes\nNOT = { has_variable = mca_frost_stage }",
        after="set_variable = { name = mca_frost_stage value = 1 }")

m.mod("mca_frost_reserves", "The State Coal Reserve", "The government broke Frostwick's corner by opening its own reserves.", "modifier_coins_positive.dds", state_standard_of_living_add=0.5)
m.mod("mca_frost_paid_price", "Frostwick's Prices", "We paid what the Frost King asked, and every family felt it.", "modifier_coins_negative.dds", state_standard_of_living_add=-0.5)
FROST_CORNER_COLD = f"{F} has struck again. Since the summer his agents have quietly bought up nearly all the coal in [ROOT.GetCountry.GetName], and now that the first snow has fallen, he has doubled the price. Families are burning furniture, and the factories are rationing their boilers.\n\nFrostwick says he is only doing what any good businessman would."
FROST_CORNER_WARM = f"{F} has struck again. Since the spring his agents have quietly bought up nearly all the ice, the lamp oil and the candles in [ROOT.GetCountry.GetName], and now that the Christmas heat has come, he has doubled the price. Nobody can keep food cold or light a Christmas window without paying him.\n\nFrostwick says he is only doing what any good businessman would."
m.event(21, "The Frost King's Corner",
        "",
        "\"He doesn't make anything. He just owns it before you need it.\"",
        [dict(text="Open the state reserves and break his corner.", effect="change_variable = { name = mca_frost_score add = 2 }\nadd_treasury = mca_saga_cost_one\nadd_modifier = { name = mca_frost_reserves months = 12 }"),
         dict(text="Cap the price by law.", effect="change_variable = { name = mca_frost_score add = 1 }\n" + ig("ig_industrialists", "displeased") + "\n" + ig("ig_trade_unions")),
         dict(text="Pay his price this winter.", effect="add_modifier = { name = mca_frost_paid_price months = 12 }\nmca_cheer_minus_10 = yes")],
        "europenorthamerica_rich_and_poor", icon="event_trade.dds",
        trigger="is_player = yes\nhas_variable = mca_frost_stage",
        descs=[("mca_warm_christmas = yes", FROST_CORNER_WARM), (None, FROST_CORNER_COLD)],
        after="set_variable = { name = mca_frost_stage value = 2 }")

m.mod("mca_frost_sponsored", "Frostwick's Christmas", "The national Christmas now carries the Frostwick name, and the Frostwick price.", "modifier_coins_negative.dds", country_legitimacy_base_add=-5)
m.mod("mca_frost_subscription", "The People's Christmas Subscription", "A penny from every household pays for the national Christmas, so no one man can buy it.", "modifier_flag_positive.dds", country_legitimacy_base_add=5)
m.event(22, "Frostwick's Christmas",
        f"{F} has made the government an offer. He will pay for the whole national Christmas: the tree in the capital, the lights, the parade, a present for every child. In return, it will be called Frostwick's Christmas, and every present will come in a Frostwick box.\n\nThe Treasury is tempted. Austin has gone very red in the face.",
        "\"Merry Christmas, brought to you by Frostwick.\"",
        [dict(text="Take his money.", effect="add_treasury = mca_saga_gain_one\nadd_modifier = { name = mca_frost_sponsored months = 36 }\nmca_cheer_minus_10 = yes"),
         dict(text="Refuse him in public.", effect="change_variable = { name = mca_frost_score add = 2 }\nmca_cheer_10 = yes\n" + ig("ig_industrialists", "displeased")),
         dict(text="Let Austin raise a people's subscription instead.", effect="change_variable = { name = mca_frost_score add = 1 }\nadd_modifier = { name = mca_frost_subscription months = 36 }\nmca_cheer_5 = yes")],
        "europenorthamerica_capitalists_meeting", icon="event_scales.dds", portrait=True,
        trigger="is_player = yes\nhas_variable = mca_frost_stage",
        after="set_variable = { name = mca_frost_stage value = 3 }")

m.mod("mca_frost_broken", "The Frost King Is Broken", "Frostwick's trusts were broken up, and the toy makers are free again.", "modifier_statue_positive.dds", country_prestige_add=15, state_standard_of_living_add=0.5)
m.mod("mca_frost_redeemed", "Frostwick's Second Christmas", "The Frost King gave half his fortune to the nation's orphanages. Nobody saw it coming.", "modifier_flag_positive.dds", country_legitimacy_base_add=5, state_standard_of_living_add=0.5)
m.mod("mca_frost_compact", "The Christmas Compact", "Frostwick keeps his factories, and the government keeps his prices honest.", "modifier_documents_positive.dds", building_throughput_add=0.01, country_legitimacy_base_add=3)
m.mod("mca_frost_grip", "The Frost King's Grip", "Cornelius Frostwick owns Christmas in this country, and he charges for it.", "modifier_coins_negative.dds", building_throughput_add=0.01, state_standard_of_living_add=-0.5, country_legitimacy_base_add=-5)
STRONG = "var:mca_frost_score >= 4"
MIDDLE = "var:mca_frost_score >= 2"
m.event(23, "The Reckoning of the Frost King",
        "",
        "\"Even a Frost King melts in the end.\"",
        [dict(text="Break up his trusts.", trigger=STRONG, effect="set_variable = { name = mca_frost_end value = 1 }\nadd_modifier = { name = mca_frost_broken months = 240 }\nmca_cheer_20 = yes\n" + ig("ig_industrialists", "displeased")),
         dict(text="Offer him a second chance, if he pays for it.", trigger=STRONG, effect="set_variable = { name = mca_frost_end value = 2 }\nadd_modifier = { name = mca_frost_redeemed months = 240 }\nmca_cheer_20 = yes"),
         dict(text="Sign the Christmas Compact.", trigger=f"NOT = {{ {STRONG} }}\n{MIDDLE}", effect="set_variable = { name = mca_frost_end value = 3 }\nadd_modifier = { name = mca_frost_compact months = 120 }\nmca_cheer_10 = yes"),
         dict(text="He has won this round.", trigger=f"NOT = {{ {MIDDLE} }}", effect="set_variable = { name = mca_frost_end value = 4 }\nadd_modifier = { name = mca_frost_grip months = 120 }"),
         dict(text="Austin will not let it end like this.", trigger=f"NOT = {{ {MIDDLE} }}", effect="set_variable = { name = mca_frost_end value = 3 }\nadd_treasury = mca_saga_cost_one\nadd_modifier = { name = mca_frost_compact months = 60 }\nmca_cheer_5 = yes")],
        "unspecific_signed_contract", icon="event_scales.dds", portrait=True,
        trigger="is_player = yes\nhas_variable = mca_frost_stage", album=("option", "end"),
        descs=[(STRONG, f"It is over for the Frost King. Every time {F} tried to buy Christmas, the nation stood in his way, and now his banks are calling in his loans. He has come to the palace in person, hat in hand, to ask what the government means to do with him.\n\nAustin, who has waited four Christmases for this, has offered him a mince pie."),
               (MIDDLE, f"Four Christmases after he arrived, {F} has asked for peace. He still owns the toy factories, but the government has stopped him from owning everything else, and he is tired of fighting. He proposes a Christmas Compact: he keeps his business and keeps his prices fair, and both sides stop calling each other names in the newspapers.\n\nAustin thinks it is the best deal on offer."),
               (None, f"Four Christmases after he arrived, {F} owns Christmas in [ROOT.GetCountry.GetName]. His name is on the tree in the capital, on the lights, on every present. He has sent Austin a Frostwick box with a Frostwick scarf in it.\n\nAustin has not opened it. He says there is still one thing the government can do.")],
        after="set_variable = mca_frost_done\nremove_variable = mca_frost_stage\nremove_variable = mca_frost_score")

# ------------------------------------------------------------ The Chronicle (an epilogue to Austin's storylines)
m.customloc.append("""mca_chron_war = {
	type = country
	text = {
		trigger = { has_variable = mca_wars_won var:mca_wars_won >= 3 }
		localization_key = mca_chron_war_many
	}
	text = {
		trigger = { has_variable = mca_wars_lost var:mca_wars_lost >= 1 }
		localization_key = mca_chron_war_lost
	}
	text = {
		trigger = { has_variable = mca_wars_won var:mca_wars_won >= 1 }
		localization_key = mca_chron_war_some
	}
	text = {
		localization_key = mca_chron_war_peace
		fallback = yes
	}
}

mca_chron_laws = {
	type = country
	text = {
		trigger = { has_law = law_type:law_universal_suffrage }
		localization_key = mca_chron_laws_vote
	}
	text = {
		trigger = { has_law = law_type:law_worker_protections }
		localization_key = mca_chron_laws_work
	}
	text = {
		trigger = { has_law = law_type:law_compulsory_primary_school }
		localization_key = mca_chron_laws_school
	}
	text = {
		localization_key = mca_chron_laws_old
		fallback = yes
	}
}

mca_chron_economy = {
	type = country
	text = {
		trigger = { gdp_ranking = 1 }
		localization_key = mca_chron_econ_top
	}
	text = {
		trigger = { gdp_ranking <= 5 }
		localization_key = mca_chron_econ_great
	}
	text = {
		localization_key = mca_chron_econ_small
		fallback = yes
	}
}

mca_chron_humbug = {
	type = country
	text = {
		trigger = { has_variable = mca_humbug_done }
		localization_key = mca_chron_humbug_done
	}
	text = {
		localization_key = mca_chron_humbug_out
		fallback = yes
	}
}
""")
m.L("mca_chron_war_many", "We have won [ROOT.GetCountry.MakeScope.Var('mca_wars_won').GetValue|0] war goals, and the old soldiers still sing about them at Christmas.")
m.L("mca_chron_war_lost", "We have lost wars as well as fought them, and every town remembers someone who did not come home.")
m.L("mca_chron_war_some", "We fought when we had to, and we won.")
m.L("mca_chron_war_peace", "We have kept the peace, and no soldier of ours has spent Christmas in a trench.")
m.L("mca_chron_laws_vote", "Every citizen now has a vote, and Austin voted first.")
m.L("mca_chron_laws_work", "The factories close on Christmas Day by law, and the workers are protected all year round.")
m.L("mca_chron_laws_school", "Every child goes to school, and every child can read a Christmas card.")
m.L("mca_chron_laws_old", "Our laws have changed slowly, and some say not at all.")
m.L("mca_chron_econ_top", "Ours is the greatest economy in the world.")
m.L("mca_chron_econ_great", "Ours is one of the great economies of the world.")
m.L("mca_chron_econ_small", "We are not the richest nation in the world, but we are richer than we were.")
m.L("mca_chron_humbug_done", "And Baron Humbug was beaten.")
m.L("mca_chron_humbug_out", "Baron Humbug is still out there somewhere, sulking.")

m.mod("mca_chron_soldiers", "Dedicated to the Soldiers", "Austin's chronicle was dedicated to the soldiers who won our wars.", "modifier_rifle_positive.dds", country_prestige_add=20, unit_morale_recovery_mult=0.05)
m.mod("mca_chron_reformers", "Dedicated to the Reformers", "Austin's chronicle was dedicated to the people who changed our laws.", "modifier_documents_positive.dds", country_legitimacy_base_add=5, country_radicals_from_legitimacy_mult=-0.1)
m.mod("mca_chron_builders", "Dedicated to the Builders", "Austin's chronicle was dedicated to the workers who built our economy.", "modifier_gear_positive.dds", country_construction_add=5, country_prestige_add=10)
m.mod("mca_chron_peacemakers", "Dedicated to the Peacemakers", "Austin's chronicle was dedicated to everyone who kept the peace.", "modifier_documents_positive.dds", country_influence_add=15, country_infamy_decay_mult=0.15)
m.mod("mca_chron_everyone", "Dedicated to Everyone", "Austin's chronicle was dedicated to the whole nation.", "modifier_flag_positive.dds", country_legitimacy_base_add=3)
NO_WARS = "is_at_war = no\nOR = {\n\tNOT = { has_variable = mca_wars_won }\n\tvar:mca_wars_won = 0\n}\nOR = {\n\tNOT = { has_variable = mca_wars_lost }\n\tvar:mca_wars_lost = 0\n}"
m.event(40, "The Chronicle of Austin's Christmases",
        "Now that his great project is finished, Austin has spent the autumn writing it all down: a chronicle of every Christmas since the letter from the North Pole. He read the last chapter aloud at the palace tonight.\n\n[ROOT.GetCountry.GetCustom('mca_chron_war')] [ROOT.GetCountry.GetCustom('mca_chron_laws')] [ROOT.GetCountry.GetCustom('mca_chron_economy')] [ROOT.GetCountry.GetCustom('mca_chron_humbug')]\n\nOnly the dedication is left to write.",
        "\"Every chapter was a Christmas.\"",
        [dict(text="To the soldiers who won our wars.", trigger="has_variable = mca_wars_won\nvar:mca_wars_won >= 2", effect="add_modifier = { name = mca_chron_soldiers months = 600 }\n" + ig("ig_armed_forces")),
         dict(text="To the people who changed our laws.", trigger="mca_saga_reform_laws = yes", effect="add_modifier = { name = mca_chron_reformers months = 600 }\n" + ig("ig_intelligentsia")),
         dict(text="To the workers who built our economy.", trigger="OR = {\n\tgdp_ranking <= 5\n\thas_variable = mca_powerhouse\n}", effect="add_modifier = { name = mca_chron_builders months = 600 }\n" + ig("ig_trade_unions")),
         dict(text="To everyone who kept the peace.", trigger=NO_WARS, effect="add_modifier = { name = mca_chron_peacemakers months = 600 }"),
         dict(default=True, text="To everyone.", effect="add_modifier = { name = mca_chron_everyone months = 600 }\nmca_cheer_10 = yes")],
        "europenorthamerica_art_gallery", icon="event_newspaper.dds", portrait=True,
        trigger="is_player = yes\nhas_variable = mca_path_done\nNOT = { has_variable = mca_chronicle_done }",
        immediate="set_variable = mca_chronicle_done", album=("option", "chron"))

# ------------------------------------------------------------ The Lean Years (the Ledger's fifth band)
m.mod("mca_lean_plan", "The Christmas Plan for Industry", "The government is spending its way out of the lean years.", "modifier_gear_positive.dds", country_construction_add=15)
m.mod("mca_lean_mend", "Make Do and Mend", "Austin's thrifty Christmas: knitted presents, paper chains and a lot of goodwill.", "modifier_flag_positive.dds", country_legitimacy_base_add=5)
m.mod("mca_lean_foreign", "Foreign Capital for Christmas", "Foreign investors were invited in to end the lean years.", "modifier_coins_positive.dds", building_throughput_add=0.02, country_influence_add=-10)
m.event(50, "The Lean Years",
        "For the third Christmas in a row, the Treasury's report has nothing to celebrate. The economy has not grown, wages have not risen and the shops on the high street have given up on new window displays. The newspapers have started calling them the Lean Years.\n\nAustin says three thin Christmases are not a crisis yet, but a fourth would be.",
        "\"Thin years make thick coats.\"",
        [dict(text="A Christmas Plan for Industry.", effect="add_treasury = mca_saga_cost_one\nadd_modifier = { name = mca_lean_plan months = 60 }\n" + ig("ig_industrialists")),
         dict(text="Austin's make-do-and-mend Christmas.", effect="add_modifier = { name = mca_lean_mend months = 36 }\nmca_cheer_10 = yes"),
         dict(text="Invite foreign capital in.", effect="add_modifier = { name = mca_lean_foreign months = 60 }\n" + ig("ig_petty_bourgeoisie")),
         dict(text="Push our reform through to shake things up.", trigger="enacting_any_law = yes", effect="add_law_progress = 0.1\n" + ig("ig_landowners", "displeased"))],
        "europenorthamerica_rich_and_poor", icon="event_industry.dds", portrait=True)

m.mod("mca_lean_over", "The Lean Years Are Over", "The economy is growing again, and nobody has forgotten how thin the lean years were.", "modifier_coins_positive.dds", country_legitimacy_base_add=5, state_standard_of_living_add=0.5)
m.event(51, "The Lean Years Are Over",
        "The Treasury's report is in, and the economy is growing again. The high street shops have put their Christmas windows back up, and one of them has a sign in the window that just says THANK GOODNESS.\n\nAustin has hung a single paper chain from the lean years on the palace tree, so that nobody forgets.",
        "\"After the thin years, a thick Christmas pudding.\"",
        [dict(text="Merry Christmas, at last.", effect="add_modifier = { name = mca_lean_over months = 24 }\nmca_cheer_15 = yes")],
        "unspecific_world_fair", icon="event_industry.dds")

# ------------------------------------------------------------ Under another flag, and in the territories we rule
m.mod("mca_flag_attended", "The Governor's Reception", "We attended the overlord's Christmas reception, and were polite about it.", "modifier_documents_positive.dds", country_influence_add=10)
m.mod("mca_flag_our_way", "Christmas Our Own Way", "The nation kept its own Christmas customs, whatever the overlord prefers.", "modifier_flag_positive.dds", country_legitimacy_base_add=5, country_prestige_add=5)
m.mod("mca_flag_home_rule", "The Christmas Petition", "We used the Christmas reception to ask, politely and firmly, to run more of our own affairs.", "modifier_documents_positive.dds", country_authority_add=25)
m.event(60, "Christmas Under Another Flag",
        "[ROOT.GetCountry.GetName] is not fully its own master. The government that rules over us has sent word that its envoy will hold a Christmas reception, in its own style, with its own carols and its own flag over the door. Our ministers have been invited. So, pointedly, has Austin.\n\nIn the streets, people are keeping Christmas the way their grandparents did. Nobody asked the envoy's opinion about that.",
        "\"They can rule our ports. They cannot rule our kitchens.\"",
        [dict(text="Attend, and be polite.", effect="add_modifier = { name = mca_flag_attended months = 24 }"),
         dict(text="Keep Christmas our own way.", effect="add_modifier = { name = mca_flag_our_way months = 24 }\nmca_cheer_10 = yes"),
         dict(text="Use the evening to ask for more self-government.", effect="add_modifier = { name = mca_flag_home_rule months = 24 }\n" + ig("ig_intelligentsia"))],
        "unspecific_signed_contract", icon="event_map.dds",
        trigger="is_player = yes\nis_subject = yes", extra="cooldown = { months = 60 }")

m.mod("mca_terr_promises", "Promises Kept in the Territories", "The school and the hospital we promised were built, and the local festivals were left alone.", "modifier_documents_positive.dds", country_legitimacy_base_add=3, country_radicals_from_legitimacy_mult=-0.1)
m.mod("mca_terr_councils", "Local Councils in the Territories", "The people of our territories now have a say in their own affairs.", "modifier_documents_positive.dds", country_authority_add=-25, country_influence_add=10)
m.mod("mca_terr_pageant", "The Resented Pageant", "Our Christmas pageant in the territories was a gift nobody asked for, and everyone noticed.", "modifier_documents_negative.dds", country_prestige_add=5, country_legitimacy_base_add=-5)
m.event(61, "Christmas in the Territories",
        "The people of the territories we rule did not choose our government, and most of them do not keep our Christmas. They have their own festivals, older than our rule. This year the colonial office wants to hold a grand Christmas pageant there to show off the nation's generosity.\n\nThe local leaders have sent a reply. They would rather keep their own festivals in peace, and they would like the school and the hospital they were promised years ago.\n\nAustin read the letter twice. \"A present someone did not ask for is not a present,\" he says.",
        "\"Goodwill is not something you can deliver by order.\"",
        [dict(text="Leave the festivals alone, and build the school and the hospital.", effect="add_treasury = mca_saga_cost_half\nadd_modifier = { name = mca_terr_promises months = 60 }\nmca_cheer_5 = yes"),
         dict(text="Give local councils a say in their own affairs.", effect="add_modifier = { name = mca_terr_councils months = 60 }\n" + ig("ig_intelligentsia")),
         dict(text="Hold the pageant anyway.", effect="add_modifier = { name = mca_terr_pageant months = 24 }\nmca_cheer_minus_10 = yes")],
        "africa_diplomats_negotiating", icon="event_map.dds",
        trigger="is_player = yes\nany_scope_state = { is_incorporated = no }", extra="cooldown = { months = 60 }")

# ------------------------------------------------------------ The far north
m.mod("mca_polar_lights", "Lights Against the Polar Night", "Every northern town has a lit tree in its square through the dark weeks.", "modifier_flag_positive.dds", country_legitimacy_base_add=3, state_standard_of_living_add=0.5)
m.mod("mca_polar_lamps", "Lamps for the Northern Schools", "The state paid for lamps so that the northern schools could stay open in the dark.", "modifier_lightbulb_positive.dds", country_weekly_innovation_mult=0.05)
m.event(70, "The Polar Night",
        "In the far north of [ROOT.GetCountry.GetName], the sun has not risen for a week, and it will not rise again until after the New Year. The towns keep the dark at bay with candles in every window, crowns of candles for the girls who lead the morning processions, and bonfires on the frozen lakes.\n\nAustin, who arrived by sleigh and has not seen daylight since, asks how the nation should help the north through the long night.",
        "\"The darker the night, the brighter the candle.\"",
        [dict(text="A lit tree in every northern square.", effect="add_treasury = mca_saga_cost_half\nadd_modifier = { name = mca_polar_lights months = 12 }\nmca_cheer_10 = yes"),
         dict(text="Lamps, so the schools can stay open.", effect="add_treasury = mca_saga_cost_half\nadd_modifier = { name = mca_polar_lamps months = 24 }"),
         dict(text="Join the procession, and keep the candles burning.", effect="mca_cheer_15 = yes")],
        "europenorthamerica_springtime_of_nations", icon="event_default.dds", portrait=True,
        trigger="is_player = yes\nmca_polar_christmas = yes", immediate="set_variable = { name = mca_polar_seen days = 700 }", album=("event", "local"))

m.mod("mca_polar_winter_roads", "The Winter Roads", "The frozen rivers have been marked out as roads, and the sleigh trade runs all winter.", "modifier_gear_positive.dds", state_infrastructure_add=2)
m.mod("mca_polar_ice_fair", "The Great Ice Fair", "A Christmas fair on the frozen river draws traders from the whole north.", "modifier_coins_positive.dds", country_prestige_add=10, goods_output_groceries_mult=0.03)
m.event(71, "The Rivers Have Frozen",
        "Deep winter has come to the north of [ROOT.GetCountry.GetName], and the great rivers have frozen solid. For the next three months they are the best roads in the country: sleighs loaded with furs, timber and Christmas trees are already racing between towns that are cut off from each other for the rest of the year.\n\nThe merchants want the ice marked and policed. The towns want a Christmas fair on it.",
        "\"In summer it's a river. In winter it's a highway.\"",
        [dict(text="Mark the winter roads and keep them safe.", effect="add_treasury = mca_saga_cost_half\nadd_modifier = { name = mca_polar_winter_roads months = 24 }\n" + ig("ig_petty_bourgeoisie")),
         dict(text="Hold a great Christmas fair on the ice.", effect="add_modifier = { name = mca_polar_ice_fair months = 12 }\nmca_cheer_10 = yes")],
        "unspecific_steam_ship", icon="event_trade.dds",
        trigger="is_player = yes\nmca_polar_christmas = yes", immediate="set_variable = { name = mca_polar_seen days = 700 }", album=("event", "local"))
