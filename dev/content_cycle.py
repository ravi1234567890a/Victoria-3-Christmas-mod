"""The Winter Economy: a business cycle that plays out differently every campaign.

Every New Year the economy may move to a new phase: The Thaw, A Mild Winter,
The Christmas Rush, Tinsel Mania, The Big Freeze or The Long Winter. The odds
depend on the current phase, on the player's earlier choices and laws, and on
the years of real historical panics. Each change of phase is an event with
choices, and each phase has a modifier. Winter economic events add texture.
"""
from mcalib import Module

m = Module("mca_cycle", "mca_cycle")

PH = {1: ("thaw", "The Thaw", "modifier_coins_positive.dds", dict(building_throughput_add=0.01, country_construction_add=5),
          "The worst is over. Factories are reopening one by one, like ice cracking on a river."),
      2: ("mild", "A Mild Winter", "modifier_coins_positive.dds", dict(building_throughput_add=0.03, country_construction_add=5),
          "Steady growth, steady wages, and no one expecting anything dramatic."),
      3: ("rush", "The Christmas Rush", "modifier_coins_positive.dds", dict(building_throughput_add=0.05, country_construction_add=10, state_standard_of_living_add=0.5),
          "Orders are pouring in, shops are full and every factory is hiring for the season."),
      4: ("mania", "Tinsel Mania", "modifier_coins_positive.dds", dict(building_throughput_add=0.06, country_construction_add=15),
          "Shares in anything to do with Christmas are doubling every month. Nobody can explain why, and nobody wants it to stop."),
      5: ("freeze", "The Big Freeze", "modifier_coins_negative.dds", dict(building_throughput_add=-0.05, country_construction_add=-10, country_legitimacy_base_add=-5),
          "The banks have frozen. Credit has stopped, and factories are closing overnight."),
      6: ("long", "The Long Winter", "modifier_coins_negative.dds", dict(building_throughput_add=-0.04, country_construction_add=-5, state_standard_of_living_add=-1),
          "The economy is stuck in a deep, cold slump, and spring feels a long way off.")}
for n, (k, name, icon, t, desc) in PH.items():
    m.mod(f"mca_cycle_{k}", f"Winter Economy: {name}", desc, icon, **t)
clear_all = " ".join(f"remove_modifier = mca_cycle_{PH[n][0]}" for n in PH)
apply = "\n".join(f"{'if' if n == 1 else 'else_if'} = {{ limit = {{ var:mca_cycle_phase = {n} }} add_modifier = {{ name = mca_cycle_{PH[n][0]} }} }}" for n in PH)
m.effects.append(f"""# Replaces the Winter Economy modifier with the one for the current phase
mca_cycle_apply_phase = {{
	{clear_all}
	{apply.replace(chr(10), chr(10) + chr(9))}
}}

# Moves the Winter Economy to phase $PHASE$ at once and shows it
mca_cycle_set_phase = {{
	set_variable = {{ name = mca_cycle_phase value = $PHASE$ }}
	mca_cycle_apply_phase = yes
}}
""")
PANIC_YEARS = [1837, 1847, 1857, 1866, 1873, 1882, 1893, 1907, 1920, 1929]
m.triggers.append("""# Years in which real financial panics broke out; panics are more likely then
mca_cycle_panic_year = {
	OR = {
""" + "".join(f"\t\tAND = {{ game_date >= {y}.1.1 game_date < {y + 1}.1.1 }}\n" for y in PANIC_YEARS) + """	}
}

# Laws that let the state take over failing banks
mca_cycle_state_economy = {
	OR = {
		has_law = law_type:law_interventionism
		has_law = law_type:law_command_economy
		has_law = law_type:law_cooperative_ownership
	}
}
""")

m.values.append("""mca_cycle_cost_half = {
	value = gdp
	multiply = -0.005
}
mca_cycle_cost_one = {
	value = gdp
	multiply = -0.01
}
mca_cycle_cost_onehalf = {
	value = gdp
	multiply = -0.015
}
mca_cycle_cost_two = {
	value = gdp
	multiply = -0.02
}
mca_cycle_gain_half = {
	value = gdp
	multiply = 0.005
}
""")

# ------------------------------------------------------------ the New Year dispatcher (hidden)
def go(n):
    return f"set_variable = {{ name = mca_cycle_next value = {n} }}"

trans = f"""if = {{
	limit = {{ var:mca_cycle_phase = 1 }}
	random_list = {{
		60 = {{ {go(2)} }}
		40 = {{ modifier = {{ if = {{ limit = {{ has_variable = mca_cycle_pushed }} add = -25 }} }} {go(1)} }}
	}}
}}
else_if = {{
	limit = {{ var:mca_cycle_phase = 2 }}
	random_list = {{
		40 = {{ modifier = {{ if = {{ limit = {{ has_variable = mca_cycle_hot }} add = 20 }} }} {go(3)} }}
		50 = {{ {go(2)} }}
		10 = {{ modifier = {{ if = {{ limit = {{ mca_cycle_panic_year = yes }} add = 15 }} }} {go(5)} }}
	}}
}}
else_if = {{
	limit = {{ var:mca_cycle_phase = 3 }}
	random_list = {{
		35 = {{ modifier = {{ if = {{ limit = {{ has_variable = mca_cycle_hot }} add = 25 }} if = {{ limit = {{ has_variable = mca_cycle_cooled }} add = -30 }} }} {go(4)} }}
		40 = {{ modifier = {{ if = {{ limit = {{ has_variable = mca_cycle_cooled }} add = 20 }} }} {go(2)} }}
		25 = {{ modifier = {{ if = {{ limit = {{ mca_cycle_panic_year = yes }} add = 25 }} if = {{ limit = {{ has_variable = mca_cycle_cooled }} add = -15 }} }} {go(5)} }}
	}}
}}
else_if = {{
	limit = {{ var:mca_cycle_phase = 4 }}
	random_list = {{
		60 = {{ modifier = {{ if = {{ limit = {{ mca_cycle_panic_year = yes }} add = 25 }} if = {{ limit = {{ has_variable = mca_cycle_hot }} add = 15 }} }} {go(5)} }}
		40 = {{ {go(3)} }}
	}}
}}
else_if = {{
	limit = {{ var:mca_cycle_phase = 5 }}
	random_list = {{
		50 = {{ modifier = {{ if = {{ limit = {{ has_variable = mca_cycle_bailout }} add = -30 }} if = {{ limit = {{ has_variable = mca_cycle_let_fail }} add = 25 }} }} {go(6)} }}
		50 = {{ modifier = {{ if = {{ limit = {{ has_variable = mca_cycle_let_fail }} add = -15 }} }} {go(1)} }}
	}}
}}
else = {{
	random_list = {{
		55 = {{ modifier = {{ if = {{ limit = {{ has_variable = mca_cycle_public_works }} add = 25 }} }} {go(1)} }}
		45 = {{ modifier = {{ if = {{ limit = {{ has_variable = mca_cycle_austerity }} add = 15 }} }} {go(6)} }}
	}}
}}
"""
show = "\n".join(f"{'if' if n == 1 else 'else_if'} = {{ limit = {{ var:mca_cycle_phase = {n} }} trigger_event = {{ id = mca_cycle.{10 + n} days = 3 popup = yes }} }}" for n in PH)
winter = f"""random_list = {{
	30 = {{ }}
	10 = {{ trigger_event = {{ id = mca_cycle.20 days = 30 popup = yes }} }}
	10 = {{ trigger = {{ var:mca_cycle_phase >= 5 }} trigger_event = {{ id = mca_cycle.21 days = 30 popup = yes }} }}
	10 = {{ trigger = {{ var:mca_cycle_phase = 4 }} trigger_event = {{ id = mca_cycle.22 days = 30 popup = yes }} }}
	10 = {{ trigger = {{ var:mca_cycle_phase = 5 }} trigger_event = {{ id = mca_cycle.23 days = 30 popup = yes }} }}
	10 = {{ trigger_event = {{ id = mca_cycle.24 days = 30 popup = yes }} }}
	10 = {{ trigger = {{ var:mca_cycle_phase = 3 }} trigger_event = {{ id = mca_cycle.25 days = 30 popup = yes }} }}
	10 = {{ trigger = {{ var:mca_cycle_phase <= 2 }} trigger_event = {{ id = mca_cycle.26 days = 30 popup = yes }} }}
	10 = {{ trigger = {{ mca_cycle_has_cotton = yes }} trigger_event = {{ id = mca_cycle.27 days = 30 popup = yes }} }}
	10 = {{ trigger = {{ mca_cycle_has_timber = yes }} trigger_event = {{ id = mca_cycle.28 days = 30 popup = yes }} }}
	10 = {{ trigger = {{ mca_cycle_has_wine = yes }} trigger_event = {{ id = mca_cycle.29 days = 30 popup = yes }} }}
}}
"""
m.event(1, "", "", "", [], "", hidden=True,
        trigger="is_player = yes\nNOT = { has_variable = mca_cycle_off }",
        immediate=f"""if = {{
	limit = {{ NOT = {{ has_variable = mca_cycle_phase }} }}
	set_variable = {{ name = mca_cycle_phase value = 2 }}
	mca_cycle_apply_phase = yes
}}
else = {{
	{trans.replace(chr(10), chr(10) + chr(9))}
	if = {{
		limit = {{ NOT = {{ var:mca_cycle_next = var:mca_cycle_phase }} }}
		set_variable = {{ name = mca_cycle_phase value = var:mca_cycle_next }}
		mca_cycle_apply_phase = yes
		{show.replace(chr(10), chr(10) + chr(8 + 1) * 2)}
	}}
	remove_variable = mca_cycle_hot
	remove_variable = mca_cycle_cooled
	remove_variable = mca_cycle_pushed
	remove_variable = mca_cycle_bailout
	remove_variable = mca_cycle_let_fail
	remove_variable = mca_cycle_public_works
	remove_variable = mca_cycle_austerity
}}
{winter}""")

m.on_actions.append("""# Called from mca_yearly_pulse (common/on_actions/mca_on_actions.txt) on New Year's Day
mca_cycle_yearly = {
	events = {
		mca_cycle.1
	}
}
""")

# ------------------------------------------------------------ phase events
IGP = lambda ig, kind="pleased", mo=24: f"if = {{ limit = {{ exists = ig:{ig} }} ig:{ig} = {{ add_modifier = {{ name = mca_ig_{kind} months = {mo} }} }} }}"

m.mod("mca_cycle_recovery_push", "A Push for the Thaw", "Government money is helping the factories reopen.", "modifier_coins_positive.dds", country_construction_add=10)
m.event(11, "The Thaw",
        "The New Year's figures are in, and for the first time in a long while they are good. Shops on the high street have put their lights back up, the factory chimneys are smoking again and the banks are quietly lending.\n\nThe Treasury asks whether to help the thaw along or let it take its course.",
        "\"The ice always breaks in the end.\"",
        [dict(text="Spend to speed up the recovery.", effect="add_treasury = mca_cycle_cost_half\nadd_modifier = { name = mca_cycle_recovery_push months = 12 }\nset_variable = mca_cycle_pushed"),
         dict(text="Let the market heal on its own.", effect=IGP("ig_petty_bourgeoisie"))],
        "southamerica_factory_opening", icon="event_industry.dds")

m.mod("mca_cycle_cheap_credit", "Cheap Winter Credit", "Low interest rates are fueling new building everywhere.", "modifier_coins_positive.dds", country_construction_add=5)
m.event(12, "A Mild Winter",
        "The economy has settled into a mild winter: steady growth, steady wages and full shops. The Treasury's economists are pleased. Austin is bored.\n\nThe central bankers ask whether to keep things as they are, or cut interest rates and try for a boom.",
        "\"Boring years are good years.\"",
        [dict(text="Steady as she goes.", effect="mca_cheer_5 = yes"),
         dict(text="Cut rates. Let us have a Christmas Rush.", effect="add_modifier = { name = mca_cycle_cheap_credit months = 24 }\nset_variable = mca_cycle_hot\n" + IGP("ig_industrialists", "pleased", 12))],
        "unspecific_signed_contract", icon="event_trade.dds")

m.mod("mca_cycle_ride_boom", "Riding the Christmas Rush", "Every factory is running extra shifts.", "modifier_coins_positive.dds", building_throughput_add=0.02)
m.event(13, "The Christmas Rush",
        "It is a boom. Orders are pouring in faster than the factories can fill them, shop windows glitter from end to end of the high street, and every workshop in [ROOT.GetCountry.GetName] is hiring for the season.\n\nBooms do not last for ever. The Treasury asks whether to ride this one as hard as we can, or put some of it away for a colder winter.",
        "\"Make hay while the snow shines.\"",
        [dict(text="Ride the boom for all it is worth.", effect="add_modifier = { name = mca_cycle_ride_boom months = 12 }\nset_variable = mca_cycle_hot"),
         dict(text="Put the windfall away for a colder winter.", effect="add_treasury = mca_cycle_gain_half\nset_variable = mca_cycle_cooled")],
        "europenorthamerica_london_center", icon="event_trade.dds")

m.mod("mca_cycle_tight_money", "Tight Money", "Higher interest rates have cooled the speculators, and everyone else too.", "modifier_coins_negative.dds", country_construction_add=-5)
m.mod("mca_cycle_party_on", "The Party Goes On", "The nation is enjoying the mania while it lasts.", "modifier_flag_positive.dds", country_prestige_add=10, state_standard_of_living_add=0.5)
m.event(14, "Tinsel Mania",
        "Something strange has happened to the stock exchange. Shares in toy makers, ornament factories and Christmas tree plantations have doubled since autumn, then doubled again. Clerks are mortgaging their houses to buy shares in companies that sell tinsel. A company that has never made anything at all is the most valuable firm in the country.\n\nEvery economist in [ROOT.GetCountry.GetName] says the same thing: this will end badly. The only question is how.",
        "\"When the shoeshine boys are buying shares in tinsel, it is time to sell.\"",
        [dict(text="Let the party go on.", effect="add_modifier = { name = mca_cycle_party_on months = 12 }\nset_variable = mca_cycle_hot\nmca_cheer_5 = yes"),
         dict(text="Raise interest rates and let the air out slowly.", effect="add_modifier = { name = mca_cycle_tight_money months = 12 }\nmca_cycle_set_phase = { PHASE = 3 }\nset_variable = mca_cycle_cooled\n" + IGP("ig_industrialists", "displeased", 12)),
         dict(text="Ban speculation in Christmas shares.", trigger="mca_cycle_state_economy = yes",
              effect="mca_cycle_set_phase = { PHASE = 2 }\nset_variable = mca_cycle_cooled\n" + IGP("ig_petty_bourgeoisie", "displeased") + "\n" + IGP("ig_industrialists", "displeased"))],
        "europenorthamerica_capitalists_meeting", icon="event_trade.dds")

m.event(15, "The Big Freeze",
        "It started with one bank in the capital refusing to open its doors on a snowy Monday morning. By Friday, a dozen had failed. Credit has frozen solid, factories cannot pay their workers, and long queues of depositors stand in the snow outside every bank still open.\n\nThis is a panic, and the government must decide how to meet it.",
        "\"Nobody panics in a warm room. Then the fire goes out.\"",
        [dict(text="Bail out the banks.", effect="add_treasury = mca_cycle_cost_two\nset_variable = mca_cycle_bailout\n" + IGP("ig_industrialists") + "\n" + IGP("ig_trade_unions", "displeased")),
         dict(text="Let the weak banks fail.", effect="set_variable = mca_cycle_let_fail\nif = { limit = { has_law = law_type:law_laissez_faire } " + IGP("ig_industrialists") + " }\n" + IGP("ig_trade_unions", "displeased")),
         dict(text="Take the frozen banks into state hands.", trigger="mca_cycle_state_economy = yes",
              effect="add_treasury = mca_cycle_cost_one\nset_variable = mca_cycle_bailout\nadd_modifier = { name = mca_ref_press months = 24 }\n" + IGP("ig_industrialists", "furious") + "\n" + IGP("ig_trade_unions"))],
        "europenorthamerica_rich_and_poor", icon="event_protest.dds",
        descs=[("mca_warm_christmas = yes",
                "It started with one bank in the capital refusing to open its doors on a sweltering Monday morning. By Friday, a dozen had failed. The streets are baking in the heat, but credit has frozen solid, factories cannot pay their workers, and long queues of depositors stand in the sun outside every bank still open.\n\nThis is a panic, and the government must decide how to meet it."),
               (None,
                "It started with one bank in the capital refusing to open its doors on a snowy Monday morning. By Friday, a dozen had failed. Credit has frozen solid, factories cannot pay their workers, and long queues of depositors stand in the snow outside every bank still open.\n\nThis is a panic, and the government must decide how to meet it.")])

m.mod("mca_cycle_snow_works", "Clearing the Snow", "Public works programs are putting the unemployed to work on roads, railways and bridges.", "modifier_gear_positive.dds", country_construction_add=15)
m.mod("mca_cycle_soup", "Christmas Soup Kitchens", "Nobody starves this winter, whatever the economy does.", "modifier_coins_positive.dds", state_standard_of_living_add=1, state_mortality_mult=-0.05)
m.mod("mca_cycle_belt", "Tightened Belts", "The government has cut spending to the bone. The budget balances. The people do not forgive.", "modifier_coins_negative.dds", country_legitimacy_base_add=-5)
m.event(16, "The Long Winter",
        "The panic is over, but the slump is not. A year after the banks froze, half the factories in [ROOT.GetCountry.GetName] are still idle, the unemployed are queuing at charity kitchens, and the winter seems to have no end.\n\nThe government must decide what it can do to bring spring sooner.",
        "\"It is the longest winter anyone can remember.\"",
        [dict(text="Public works: clear the snow and build the roads.", effect="add_treasury = mca_cycle_cost_onehalf\nadd_modifier = { name = mca_cycle_snow_works months = 24 }\nset_variable = mca_cycle_public_works\n" + IGP("ig_trade_unions")),
         dict(text="Christmas soup kitchens in every town.", effect="add_treasury = mca_cycle_cost_one\nadd_modifier = { name = mca_cycle_soup months = 12 }\nmca_cheer_10 = yes"),
         dict(text="Balance the budget. Austerity.", effect="add_treasury = mca_cycle_gain_half\nadd_modifier = { name = mca_cycle_belt months = 24 }\nset_variable = mca_cycle_austerity\n" + IGP("ig_landowners"))],
        "asia_poor_people_moving", icon="event_protest.dds")

# ------------------------------------------------------------ winter economic events
m.mod("mca_cycle_frozen_harbors", "Frozen Harbors", "The ice has closed our harbors and the winter trade has stopped.", "modifier_coins_negative.dds", building_throughput_add=-0.02)
m.mod("mca_cycle_icebreakers", "Icebreakers in the Harbors", "We paid to keep the harbors open all winter.", "modifier_coins_positive.dds", building_throughput_add=0.01)
m.event(20, "Frozen Harbors",
        "The coldest winter in years has frozen our harbors solid. Ships are trapped at their moorings, warehouses are full of goods nobody can ship, and the price of everything that arrives by sea is climbing.",
        "\"The sea has closed for the season.\"",
        [dict(text="Hire icebreakers to keep the harbors open.", effect="add_treasury = mca_cycle_cost_half\nadd_modifier = { name = mca_cycle_icebreakers months = 6 }"),
         dict(text="Wait for the thaw.", effect="add_modifier = { name = mca_cycle_frozen_harbors months = 6 }")],
        "unspecific_steam_ship", icon="event_trade.dds", extra="cooldown = { months = 24 }",
        trigger="is_player = yes\nNOT = { mca_warm_christmas = yes }")

m.mod("mca_cycle_famine_relief", "Winter Famine Relief", "Government grain is keeping the hungry alive.", "modifier_coins_positive.dds", state_mortality_mult=-0.1)
m.mod("mca_cycle_famine", "A Winter Famine", "Hunger has come with the snow.", "modifier_coins_negative.dds", state_mortality_mult=0.1, state_standard_of_living_add=-1)
m.event(21, "A Winter Famine",
        "With the economy frozen, a bad harvest has turned into a hungry winter. In the poorest districts, families are burning their furniture for warmth and going without bread.",
        "Hard times and hard winters arrive together.",
        [dict(text="Open the state granaries.", effect="add_treasury = mca_cycle_cost_one\nadd_modifier = { name = mca_cycle_famine_relief months = 12 }\nmca_cheer_10 = yes"),
         dict(text="Leave relief to the churches and charities.", effect="add_modifier = { name = mca_cycle_famine months = 12 }\n" + IGP("ig_devout") + "\nmca_cheer_minus_10 = yes")],
        "asia_dead_cattle_poor_harvest", icon="event_skull.dds", extra="cooldown = { months = 36 }",
        descs=[("mca_warm_christmas = yes",
                "With the economy frozen, a bad harvest has turned into a hungry season. In the poorest districts, families are selling their furniture to buy bread, and many are going without."),
               (None,
                "With the economy frozen, a bad harvest has turned into a hungry winter. In the poorest districts, families are burning their furniture for warmth and going without bread.")])

m.mod("mca_cycle_toy_shares", "The Great Toy Speculation", "Everyone in the country seems to own shares in a toy company.", "modifier_coins_positive.dds", country_construction_add=5, country_prestige_add=5)
m.event(22, "The Great Toy Speculation",
        "The newspapers report that a share in the Northern Toy and Ornament Company sold this morning for more than a house. The company has yet to make a single toy. Its directors say the factory is coming in spring.",
        "\"What goes up...\"",
        [dict(text="Buy shares for the treasury. Why not?", effect="add_treasury = mca_cycle_gain_half\nset_variable = mca_cycle_hot"),
         dict(text="Warn the public in a Christmas address.", effect="add_modifier = { name = mca_ref_press months = 12 }\nset_variable = mca_cycle_cooled")],
        "europenorthamerica_london_center", icon="event_newspaper.dds", extra="cooldown = { months = 24 }")

m.mod("mca_cycle_bank_guarantee", "The Boxing Day Guarantee", "The government has promised that no saver will lose a penny.", "modifier_documents_positive.dds", country_legitimacy_base_add=5)
m.event(23, "The Boxing Day Bank Run",
        "On Boxing Day, a rumor spread that the largest savings bank in the capital was about to close. By noon a crowd of thousands was outside its doors, many still carrying Christmas parcels, demanding their money.",
        "\"Everybody wants their savings at once, and nobody has them.\"",
        [dict(text="Guarantee every saver's deposits.", effect="add_treasury = mca_cycle_cost_one\nadd_modifier = { name = mca_cycle_bank_guarantee months = 24 }\nset_variable = mca_cycle_bailout"),
         dict(text="Let the bank close its doors.", effect="add_modifier = { name = mca_cycle_belt months = 12 }\nset_variable = mca_cycle_let_fail")],
        "europenorthamerica_rich_and_poor", icon="event_protest.dds", extra="cooldown = { months = 24 }")

m.mod("mca_cycle_coal_requisition", "Coal Requisitioned", "The government is rationing coal to keep homes warm.", "modifier_documents_positive.dds", state_standard_of_living_add=0.5, building_throughput_add=-0.01)
m.mod("mca_cycle_coal_prices", "Dear Coal", "Coal prices have soared this winter.", "modifier_coins_negative.dds", state_standard_of_living_add=-0.5)
m.event(24, "The Coal Shortage",
        "The winter is bitter and coal is running short. Prices have tripled since November. Factory owners want every ton for their furnaces. Families want it for their stoves.",
        "\"You cannot eat coal, but you cannot live without it in December.\"",
        [dict(text="Requisition coal for homes first.", effect="add_modifier = { name = mca_cycle_coal_requisition months = 6 }\n" + IGP("ig_industrialists", "displeased", 12) + "\nmca_cheer_5 = yes"),
         dict(text="Let the market set the price.", effect="add_modifier = { name = mca_cycle_coal_prices months = 6 }\n" + IGP("ig_industrialists", "pleased", 12))],
        "asia_factory_accident", icon="event_industry.dds", extra="cooldown = { months = 24 }")

m.mod("mca_cycle_seasonal_contracts", "Permanent Christmas Contracts", "Seasonal workers hired for the rush have been kept on.", "modifier_coins_positive.dds", state_standard_of_living_add=0.5)
m.event(25, "The Christmas Hiring Boom",
        "The Christmas Rush has created more jobs than there are workers. Factories are sending agents to the countryside to hire anyone who can carry a box. When January comes, the new workers will want to know if they can stay.",
        "Every pair of hands is wanted this winter.",
        [dict(text="Encourage employers to keep them on.", effect="add_modifier = { name = mca_cycle_seasonal_contracts months = 24 }\n" + IGP("ig_trade_unions")),
         dict(text="Seasonal work is seasonal.", effect=IGP("ig_industrialists"))],
        "southamerica_factory_opening", icon="event_industry.dds", extra="cooldown = { months = 24 }")

m.mod("mca_cycle_winter_savings", "Christmas Savings Clubs", "Families are putting a little away every week for next Christmas.", "modifier_coins_positive.dds", country_minting_mult=0.05)
m.event(26, "The Christmas Savings Clubs",
        "In factories and parishes across the country, workers have started Christmas savings clubs: a few coins a week, paid out every December. The banks would like the government to encourage them.",
        "A little every week makes a merry December.",
        [dict(text="Encourage them with a small state bonus.", effect="add_treasury = mca_cycle_cost_half\nadd_modifier = { name = mca_cycle_winter_savings months = 60 }\nmca_cheer_5 = yes"),
         dict(text="It is the people's own business.", effect="mca_cheer_5 = yes")],
        "europenorthamerica_london_center", icon="event_trade.dds", extra="cooldown = { months = 60 }")

# ------------------------------------------------------------ toggles
m.decision("mca_cycle_off_decision", "Winter Economy: Turn Off",
           "Stop the Winter Economy business cycle for this campaign. Its current modifier is removed. You can turn it back on at any time.",
           f"""is_shown = {{
	is_player = yes
	NOT = {{ has_variable = mca_cycle_off }}
}}
possible = {{
	always = yes
}}
when_taken = {{
	set_variable = mca_cycle_off
	{clear_all}
}}""")
m.decision("mca_cycle_on_decision", "Winter Economy: Turn On",
           "Start the Winter Economy business cycle again. It resumes next New Year in A Mild Winter.",
           """is_shown = {
	is_player = yes
	has_variable = mca_cycle_off
}
possible = {
	always = yes
}
when_taken = {
	remove_variable = mca_cycle_off
	remove_variable = mca_cycle_phase
}""")

# ------------------------------------------------------------ winter goods: shortages in a boom, gluts in a slump
m.triggers.append("""# The country grows cotton, fells timber or makes wine
mca_cycle_has_cotton = {
	any_scope_state = { any_scope_building = { is_building_type = building_cotton_plantation } }
}
mca_cycle_has_timber = {
	any_scope_state = { any_scope_building = { is_building_type = building_logging_camp } }
}
mca_cycle_has_wine = {
	any_scope_state = { any_scope_building = { is_building_type = building_vineyard_plantation } }
}
""")
GLUT = "has_variable = mca_cycle_phase\nvar:mca_cycle_phase >= 5"

m.mod("mca_cycle_coat_drive", "The Winter Coat Drive", "The state bought up cloth and sewed coats for the poor.", "modifier_coins_positive.dds", state_standard_of_living_add=0.5)
m.mod("mca_cycle_cotton_mills", "Cotton for the Mills", "Cheap cotton is keeping the cloth mills busy through the winter.", "modifier_gear_positive.dds", goods_output_fabric_mult=0.05)
m.event(27, "The Winter Coat Problem", "",
        "\"Cloth is cheap when nobody is buying, and dear when everybody is cold.\"",
        [dict(text="Buy cloth and sew coats for the poor.", effect="add_treasury = mca_cycle_cost_half\nadd_modifier = { name = mca_cycle_coat_drive months = 12 }\nmca_cheer_10 = yes"),
         dict(text="Help the mills spin more cloth.", effect="add_modifier = { name = mca_cycle_cotton_mills months = 24 }\n" + IGP("ig_industrialists")),
         dict(text="Leave it to the drapers.", effect=IGP("ig_petty_bourgeoisie", "pleased", 12))],
        "europenorthamerica_rich_and_poor", icon="event_trade.dds", trigger="is_player = yes\nmca_cycle_has_cotton = yes",
        descs=[(GLUT, "With the economy frozen, nobody is buying cloth, and the cotton growers of [ROOT.GetCountry.GetName] have bales piled to the roof of every warehouse. Prices have collapsed. In the same streets, families who cannot afford a winter coat are wearing two summer ones.\n\nThe growers want the state to buy their cotton. The charities have a suggestion for what to do with it."),
               (None, "Christmas orders for warm clothes have emptied the drapers' shelves across [ROOT.GetCountry.GetName]. The cloth mills cannot get enough cotton, the price of a winter coat has doubled since October, and the poorest families are going without.\n\nThe mill owners want help. The charities want coats.")],
        extra="cooldown = { months = 36 }")

m.mod("mca_cycle_timber_build", "The Timber Year", "Cheap timber went into new houses and workshops.", "modifier_gear_positive.dds", country_construction_add=10)
m.mod("mca_cycle_tree_market", "A Christmas Tree for Every Home", "Every family in the cities has a Christmas tree this year.", "modifier_flag_positive.dds", country_legitimacy_base_add=3)
m.event(28, "The Christmas Tree Trade", "",
        "\"You can't build a house out of tinsel.\"",
        [dict(text="Put the timber into new building.", effect="add_modifier = { name = mca_cycle_timber_build months = 12 }\n" + IGP("ig_industrialists", "pleased", 12)),
         dict(text="A Christmas tree for every home.", effect="add_treasury = mca_cycle_cost_half\nadd_modifier = { name = mca_cycle_tree_market months = 12 }\nmca_cheer_10 = yes"),
         dict(text="Let the timber merchants sort it out.", effect=IGP("ig_landowners", "pleased", 12))],
        "unspecific_steam_ship", icon="event_trade.dds", trigger="is_player = yes\nmca_cycle_has_timber = yes",
        descs=[(GLUT, "The slump has stopped the building trade, and the logging camps of [ROOT.GetCountry.GetName] have nowhere to send their timber. The rivers are jammed with floating logs, and the loggers have started cutting Christmas trees instead, selling them for pennies on every street corner.\n\nThe Treasury points out that timber has never been cheaper. Austin points out that Christmas trees have never been cheaper either."),
               (None, "Builders, shipwrights and Christmas tree sellers are all fighting over the same timber this winter. The logging camps of [ROOT.GetCountry.GetName] cannot keep up, and the price of a Christmas tree in the capital is now higher than a week's wages.\n\nThe builders want the timber for houses. The city wants its Christmas trees.")],
        extra="cooldown = { months = 36 }")

m.mod("mca_cycle_wine_export", "The Christmas Wine Trade", "Our wine is on Christmas tables abroad.", "modifier_coins_positive.dds", goods_output_wine_mult=0.1)
m.mod("mca_cycle_mulled_wine", "Mulled Wine for All", "The state bought the surplus and served it hot in every square.", "modifier_flag_positive.dds", state_standard_of_living_add=0.5)
m.event(29, "The Mulled Wine Question", "",
        "\"In vino, Christmas.\"",
        [dict(text="Sell it abroad as Christmas wine.", effect="add_modifier = { name = mca_cycle_wine_export months = 24 }\n" + IGP("ig_landowners", "pleased", 12)),
         dict(text="Mulled wine in every square, on the state.", effect="add_treasury = mca_cycle_cost_half\nadd_modifier = { name = mca_cycle_mulled_wine months = 12 }\nmca_cheer_15 = yes"),
         dict(text="Let the market decide.", effect=IGP("ig_petty_bourgeoisie", "pleased", 12))],
        "middleeast_middleclass_cafe", icon="event_trade.dds", trigger="is_player = yes\nmca_cycle_has_wine = yes",
        descs=[(GLUT, "Nobody can afford wine in a slump, and the vineyards of [ROOT.GetCountry.GetName] are drowning in it. The cellars are full, last year's barrels are still unsold, and the growers are threatening to pour the new vintage into the river.\n\nAustin is horrified, and has suggested several better uses for it."),
               (None, "Every Christmas table in [ROOT.GetCountry.GetName] wants wine this year, and the vineyards cannot keep up. The price of a bottle has doubled, the taverns are watering their mulled wine, and there have been arrests at a wine auction.\n\nThe growers want to sell abroad, where prices are higher still. The taverns want it kept at home.")],
        extra="cooldown = { months = 36 }")
