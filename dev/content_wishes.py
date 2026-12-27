"""Austin's Christmas Wishes: a random draw of 3 of 11 long-term national goals.

Each wish has three tiers (First Snow, Deep Winter, Christmas Miracle). Goals are
set relative to the country's own size when a tier starts, so every wish works
for every country. Tier 3 has two alternate endings.
"""
from mcalib import Module

m = Module("mca_wishes", "mca_wish")

TIER_NAME = {1: "First Snow", 2: "Deep Winter", 3: "Christmas Miracle"}
TIER_TIMEOUT = {1: 3650, 2: 5475, 3: 7300}
TIER_MONTHS = {1: 120, 2: 240}
TIER_CHEER = {1: "mca_cheer_10", 2: "mca_cheer_15", 3: "mca_cheer_25"}

# key, name, video, je icon, eligibility, metric, goals{tier: goal_add_value}, offer text, goal text{tier}, rewards
W = []

def wish(**k):
    W.append(k)

def rel(metric, mult, minimum):
    return f"value = {metric}\nmultiply = {mult}\nmin = {minimum}"

def add(n):
    return f"value = {n}"

def to_target(metric, target):
    return f"value = {target}\nsubtract = {metric}\nmin = 1"

wish(key="workshop", name="Santa's Workshop of the World", video="southamerica_factory_opening", icon="event_industry.dds",
     elig="", metric="root.building_levels",
     goals={1: rel("root.building_levels", 0.25, 10), 2: rel("root.building_levels", 0.4, 20), 3: rel("root.building_levels", 0.6, 30)},
     offer="Austin wishes for an economy so powerful that the whole world's Christmas presents are made here. Grow our industry and infrastructure.",
     goal={1: "Expand our building levels by a quarter.", 2: "Expand our building levels by 40 percent more.", 3: "Expand our building levels by 60 percent more."},
     rewards={
        1: [("Toy factories in every town.", dict(goods_output_furniture_mult=0.1, building_throughput_add=0.02)),
            ("Train a new generation of craftsmen.", dict(country_construction_add=10))],
        2: [("Run the workshops through the night.", dict(building_throughput_add=0.04)),
            ("Build the roads and railways the sleighs need.", dict(country_construction_add=15, state_infrastructure_add=3))],
        3: [("The Workshop of the World", "Our factories make the presents of half the world, and the industrialists toast Austin's name.",
             dict(building_throughput_add=0.03, country_prestige_add=20), "ig_industrialists"),
            ("The Workers' Workshop", "The workshops belong to the nation, and every worker takes home a share of the Christmas profits.",
             dict(building_throughput_add=0.02, state_standard_of_living_add=1.5), "ig_trade_unions")]})

wish(key="market", name="The Great Christmas Market", video="asia_farmers_market", icon="event_trade.dds",
     elig="", metric="root.total_trade_value",
     goals={1: rel("root.total_trade_value", 0.5, 50), 2: rel("root.total_trade_value", 0.75, 100), 3: rel("root.total_trade_value", 1, 200)},
     offer="Austin wishes for a nation at the center of the world's markets, its harbors full of ships even when the sea ices over. Grow our trade with the world.",
     goal={1: "Increase our total trade by half.", 2: "Increase our total trade by three quarters.", 3: "Double our total trade."},
     rewards={
        1: [("Fund the Christmas fairs.", dict(goods_output_groceries_mult=0.1, goods_output_liquor_mult=0.05)),
            ("Send merchants abroad with our wares.", dict(country_influence_add=15))],
        2: [("Ice-free harbors all winter.", dict(building_throughput_add=0.03)),
            ("Trade missions to every capital.", dict(country_improve_relations_speed_mult=0.25, country_influence_add=20))],
        3: [("The Great Christmas Market of the World", "Every Christmas, buyers from every continent cross the snow to trade in our capital.",
             dict(country_influence_add=40, country_prestige_add=15), "ig_petty_bourgeoisie"),
            ("Merchant Kings of Winter", "Our banks and trading houses set the winter prices of the whole world.",
             dict(building_throughput_add=0.02, country_minting_mult=0.15), "ig_industrialists")]})

wish(key="knowledge", name="The Gift of Knowledge", video="europenorthamerica_art_gallery", icon="event_default.dds",
     elig="", metric="root.techs_researched",
     goals={1: add(4), 2: add(7), 3: add(10)},
     offer="Austin wishes for a nation of inventors, where every Christmas brings a new marvel. Research new technologies.",
     goal={1: "Research 4 more technologies.", 2: "Research 7 more technologies.", 3: "Research 10 more technologies."},
     rewards={
        1: [("Christmas lectures for the public.", dict(country_tech_spread_mult=0.2)),
            ("Endow new laboratories.", dict(country_weekly_innovation_mult=0.1))],
        2: [("A prize for the invention of the year.", dict(country_tech_research_speed_mult=0.08)),
            ("Fund the universities through the winter.", dict(country_weekly_innovation_mult=0.15))],
        3: [("The Gift of Knowledge", "Our scientists unveil a new wonder every Christmas, and the world waits to see what it will be.",
             dict(country_weekly_innovation_mult=0.2, country_prestige_add=15), "ig_intelligentsia"),
            ("Knowledge for Everyone", "Free Christmas lectures, public libraries and night schools have made learning a national habit.",
             dict(country_tech_spread_mult=0.35, state_standard_of_living_add=0.5), "ig_trade_unions")]})

wish(key="hearth", name="A Warm Hearth for Every Home", video="europenorthamerica_rich_and_poor", icon="event_default.dds",
     elig="", metric="root.average_sol",
     goals={1: add(1), 2: add(1.5), 3: add(2)},
     offer="Austin wishes that no family in the nation spends Christmas cold or hungry. Raise our average standard of living.",
     goal={1: "Raise our average standard of living by 1.", 2: "Raise our average standard of living by 1.5 more.", 3: "Raise our average standard of living by 2 more."},
     rewards={
        1: [("Coal for every hearth.", dict(state_standard_of_living_add=1)),
            ("Winter doctors for the poor quarters.", dict(state_mortality_mult=-0.1))],
        2: [("A Christmas dinner on every table.", dict(state_standard_of_living_add=1.5)),
            ("The people thank the government.", dict(country_legitimacy_base_add=10))],
        3: [("A Warm Hearth for Every Home", "Even in the hardest winter, no family in the nation goes without warmth or food.",
             dict(state_standard_of_living_add=2, state_mortality_mult=-0.1), "ig_trade_unions"),
            ("The Christmas Commonwealth", "Prosperity has made the people fiercely loyal to the government that delivered it.",
             dict(country_legitimacy_base_add=15, country_loyalists_from_legitimacy_mult=0.2), "ig_petty_bourgeoisie")]})

wish(key="nicelist", name="Top of the Nice List", video="unspecific_ruler_speaking_to_people", icon="event_election.dds",
     elig="", metric="root.legitimacy",
     goals={1: to_target("root.legitimacy", 60), 2: to_target("root.legitimacy", 75), 3: to_target("root.legitimacy", 90)},
     offer="Austin wishes for a government so trusted that even Santa would vote for it. Raise our legitimacy.",
     goal={1: "Reach 60 legitimacy.", 2: "Reach 75 legitimacy.", 3: "Reach 90 legitimacy."},
     rewards={
        1: [("Strengthen the crown's hand.", dict(country_authority_add=50)),
            ("Hire honest clerks for the ministries.", dict(country_bureaucracy_add=50))],
        2: [("Use the goodwill to pass reforms.", dict(country_law_enactment_success_add=0.05)),
            ("Calm the radicals with good government.", dict(country_radicals_from_legitimacy_mult=-0.2))],
        3: [("Top of the Nice List", "No government in the world is more trusted, and none can act with more authority.",
             dict(country_legitimacy_base_add=15, country_authority_add=100), "ig_landowners"),
            ("The People's Nice List", "The government's trust is spent on reform, and the people like it even better that way.",
             dict(country_law_enactment_success_add=0.1, country_legitimacy_base_add=5), "ig_intelligentsia")]})

wish(key="stockings", name="More Stockings on the Mantel", video="europenorthamerica_springtime_of_nations", icon="event_map.dds",
     elig="", metric="root.num_incorporated_states",
     goals={1: add(2), 2: add(4), 3: add(7)},
     offer="Austin wishes for a bigger family around the Christmas fire: more provinces fully part of the nation. Incorporate more states.",
     goal={1: "Incorporate 2 more states.", 2: "Incorporate 4 more states.", 3: "Incorporate 7 more states."},
     rewards={
        1: [("Christmas roads to the new provinces.", dict(state_infrastructure_add=2, country_prestige_add=10)),
            ("Welcome settlers for the winter.", dict(state_migration_pull_mult=0.15))],
        2: [("Governors for every province.", dict(country_bureaucracy_add=75)),
            ("Calm the neighbors with Christmas gifts.", dict(country_infamy_decay_mult=0.25))],
        3: [("Stockings from Sea to Sea", "The nation now hangs its stockings from one shore to the other.",
             dict(country_prestige_add=30, country_bureaucracy_add=100), "ig_armed_forces"),
            ("The Gentle Empire", "We grew, and somehow the world forgave us for it.",
             dict(country_infamy_decay_mult=0.4, country_legitimacy_base_add=10), "ig_petty_bourgeoisie")]})

wish(key="nutcracker", name="The Nutcracker Army", video="unspecific_military_parade", icon="event_military.dds",
     elig="", metric="root.army_size",
     goals={1: rel("root.army_size", 0.3, 5), 2: rel("root.army_size", 0.5, 10), 3: rel("root.army_size", 0.75, 15)},
     offer="Austin wishes for an army as smart and steadfast as the Nutcracker's, ready for a winter campaign. Grow our army.",
     goal={1: "Grow our army by 30 percent.", 2: "Grow our army by half again.", 3: "Grow our army by three quarters again."},
     rewards={
        1: [("Drill the troops in the snow.", dict(unit_defense_mult=0.05)),
            ("Winter manoeuvres.", dict(unit_offense_mult=0.05))],
        2: [("Warm coats for every soldier.", dict(unit_morale_recovery_mult=0.15)),
            ("A nation behind its army.", dict(country_war_support_casualties_mult=-0.15))],
        3: [("The Nutcracker Guard", "Our army fights as well in a blizzard as on a summer day.",
             dict(unit_offense_mult=0.1, unit_defense_mult=0.1), "ig_armed_forces"),
            ("The Winter Soldiers", "Every victory makes the nation want another.",
             dict(unit_morale_recovery_mult=0.2, country_war_support_battles_increase_mult=0.2), "ig_rural_folk")]})

wish(key="icebreaker", name="The Icebreaker Fleet", video="unspecific_steam_ship", icon="event_military.dds",
     elig="num_ships >= 3", metric="root.num_ships",
     goals={1: rel("root.num_ships", 0.3, 3), 2: rel("root.num_ships", 0.5, 5), 3: rel("root.num_ships", 0.75, 8)},
     offer="Austin wishes for a navy that can sail when the harbors freeze and every other fleet stays home. Grow our navy.",
     goal={1: "Grow our navy by 30 percent.", 2: "Grow our navy by half again.", 3: "Grow our navy by three quarters again."},
     rewards={
        1: [("Steel bows for the winter seas.", dict(ship_armor_mult=0.05)),
            ("Keep the shipyards open all winter.", dict(country_ship_construction_efficiency_add=0.05))],
        2: [("Gunnery practice in the ice.", dict(ship_accuracy_mult=0.1)),
            ("A second shift at the docks.", dict(country_ship_construction_efficiency_add=0.1))],
        3: [("The Icebreaker Fleet", "When the sea freezes, ours is the only flag still sailing.",
             dict(ship_armor_mult=0.1, ship_accuracy_mult=0.1, country_prestige_add=15), "ig_armed_forces"),
            ("The Christmas Convoys", "Our fleet guards the world's winter trade, and the world pays us for it.",
             dict(country_ship_construction_efficiency_add=0.1, building_throughput_add=0.02, country_influence_add=20), "ig_industrialists")]})

wish(key="giant", name="Topple the Grinch", video="europenorthamerica_capitalists_meeting", icon="event_scales.dds",
     elig="gdp_ranking > 1", metric="root.mca_wish_giant_ratio",
     goals={1: "value = 10", 2: "value = 25", 3: to_target("root.mca_wish_giant_ratio", 100)},
     offer="Austin's favorite wish: take on the biggest economy in the world, the Grinch who thinks it owns Christmas, and beat it. Close the gap with the world's largest economy.",
     goal={1: "Gain 10 points on the Grinch: our GDP as a percent of theirs.", 2: "Gain 25 more points on the Grinch.", 3: "Overtake the Grinch: reach 100 percent of their GDP."},
     rewards={
        1: [("Let the newspapers crow about it.", dict(country_prestige_add=15)),
            ("Keep our heads down and keep building.", dict(building_throughput_add=0.02))],
        2: [("Prepare for a winter war, just in case.", dict(country_war_support_battles_increase_mult=0.1, unit_offense_mult=0.05)),
            ("Out-invent them.", dict(country_tech_research_speed_mult=0.05, building_throughput_add=0.02))],
        3: [("The Grinch Toppled", "We were the smaller power, and now we are the greater. Austin says this was always the plan.",
             dict(country_prestige_add=40, building_throughput_add=0.02), "ig_industrialists"),
            ("Gracious Victors", "We overtook the Grinch and then invited it to Christmas dinner. The world admires us for both.",
             dict(country_influence_add=40, country_infamy_decay_mult=0.3), "ig_intelligentsia")]})

wish(key="cards", name="Christmas Cards to the World", video="africa_diplomats_negotiating", icon="event_newspaper.dds",
     elig="", metric="root.num_positive_relations",
     goals={1: add(3), 2: add(5), 3: add(7)},
     offer="Austin wishes for a Christmas card from every capital in the world. Win the friendship of more countries.",
     goal={1: "Have positive relations with 3 more countries.", 2: "Have positive relations with 5 more countries.", 3: "Have positive relations with 7 more countries."},
     rewards={
        1: [("A Christmas ball for the ambassadors.", dict(country_influence_add=15)),
            ("Hand-written cards to every court.", dict(country_improve_relations_speed_mult=0.25))],
        2: [("Forgive old quarrels at Christmas.", dict(country_infamy_decay_mult=0.25)),
            ("Open new embassies.", dict(country_influence_add=25))],
        3: [("Christmas Cards to the World", "Every capital in the world sends us a card, and every one of them means it.",
             dict(country_influence_add=40, country_improve_relations_speed_mult=0.5), "ig_petty_bourgeoisie"),
            ("The Christmas Concert of Nations", "Our capital hosts the world's diplomats every December, and the great disputes are settled over mulled wine.",
             dict(country_prestige_add=25, country_infamy_decay_mult=0.4), "ig_intelligentsia")]})

wish(key="schools", name="A School in Every Village", video="europenorthamerica_art_gallery", icon="event_newspaper.dds",
     elig="literacy_rate < 0.7", metric="root.mca_wish_literacy_pct",
     goals={1: add(6), 2: add(8), 3: add(10)},
     offer="Austin wishes for a school in every village, so that every child in the country can read the Christmas cards they are sent. Raise our literacy.",
     goal={1: "Raise literacy by 6 points.", 2: "Raise literacy by 8 more points.", 3: "Raise literacy by 10 more points."},
     rewards={
        1: [("A Christmas book for every child.", dict(country_weekly_innovation_mult=0.05)),
            ("Night classes for the workers.", dict(state_standard_of_living_add=0.5))],
        2: [("Train a teacher for every village.", dict(country_weekly_innovation_mult=0.08)),
            ("Libraries in every market town.", dict(country_tech_spread_mult=0.15))],
        3: [("A Nation of Readers", "Every child in the country can read, and the Christmas card trade has never been better.",
             dict(country_weekly_innovation_mult=0.08, country_prestige_add=15), "ig_intelligentsia"),
            ("The Village School", "The schools belong to the villages that built them, and every one has a Christmas play.",
             dict(country_weekly_innovation_mult=0.05, state_standard_of_living_add=1), "ig_rural_folk")]})

SHORT = {'workshop': "an economy that makes the whole world's Christmas presents", 'market': "a nation at the center of the world's winter markets", 'knowledge': 'a nation of inventors with a new marvel every Christmas', 'hearth': 'a nation where no family spends Christmas cold or hungry', 'nicelist': 'a government so trusted that even Santa would vote for it', 'stockings': "more provinces fully part of the nation's Christmas family", 'nutcracker': "an army as steadfast as the Nutcracker's", 'icebreaker': 'a navy that sails when the harbors freeze', 'giant': 'overtaking the biggest economy in the world', 'cards': 'a Christmas card from every capital in the world', 'schools': 'a school in every village and a reader in every home'}
KEYS = [w["key"] for w in W]
# What each wish's target counts, and how many decimals to show it with.
UNIT = {"workshop": ("building levels", 0), "market": ("total trade", 0), "knowledge": ("technologies researched", 0),
        "hearth": ("average standard of living", 1), "nicelist": ("legitimacy", 0), "stockings": ("incorporated states", 0),
        "nutcracker": ("army size", 0), "icebreaker": ("ships", 0), "giant": ("percent of the Grinch's GDP", 0),
        "cards": ("countries with positive relations", 0),
        "schools": ("percent literacy", 0)}

# ---------------------------------------------------------------- script values and triggers
m.values.append("""# Our literacy as a percent (0 to 100). Country scope.
mca_wish_literacy_pct = {
	value = literacy_rate
	multiply = 100
}
""")
m.values.append("""# Our GDP as a percent of the Grinch's (the economy chosen for Topple the Grinch). Country scope.
mca_wish_giant_ratio = {
	value = 0
	if = {
		limit = { exists = var:mca_wish_giant }
		value = gdp
		divide = { value = var:mca_wish_giant.gdp min = 1 }
		multiply = 100
	}
}
""")
for w in W:
    extra = ("\n\t" + w["elig"]) if w["elig"] else ""
    m.triggers.append(f"""mca_wish_{w['key']}_available = {{
	NOT = {{ has_variable = mca_wish_done_{w['key']} }}
	NOT = {{ has_variable = mca_offer_{w['key']} }}{extra}
}}
""")

# ---------------------------------------------------------------- journal entries
for i, w in enumerate(W, 1):
    k = w["key"]
    for t in (1, 2, 3):
        # Remember the concrete target when the stage starts, so the journal entry can show it.
        goal_lines = "".join(chr(9) * 3 + l + chr(10) for l in w["goals"][t].split(chr(10)))
        set_target = (f"set_variable = {{\n\tname = mca_wish_target_{k}\n\tvalue = {{\n\t\tvalue = {w['metric']}\n"
                      f"\t\tadd = {{\n{goal_lines}\t\t}}\n\t}}\n}}\n")
        giant = ""
        if k == "giant" and t == 1:
            giant = """ordered_country = {
	limit = { NOT = { this = root } }
	order_by = gdp
	save_scope_as = mca_wish_giant_scope
}
set_variable = { name = mca_wish_giant value = scope:mca_wish_giant_scope }
"""
        imm = "immediate = {\n" + "".join(chr(9) + l + chr(10) for l in (giant + set_target).rstrip(chr(10)).split(chr(10))) + "}\n"
        invalid = ""
        if k == "giant":
            invalid = """outcome = {
	flags = { hidden invalid_outcome }
	conclusion_desc = je_standard_failure_conclusion_desc
	trigger = { NOT = { exists = var:mca_wish_giant } }
	effect = { trigger_event = { id = mca_wish.5 popup = yes } }
}
"""
        body = f"""activation_description = {{
	always = yes
}}
{imm}outcome = {{
	header = je_standard_completion_header
	effect_header = je_standard_on_completion_header
	color = "gold_positive"
	conclusion_desc = je_standard_completion_conclusion_desc
	trigger = {{
		scope:journal_entry = {{ is_goal_complete = yes }}
	}}
	effect = {{
		trigger_event = {{ id = mca_wish.{i * 10 + t} popup = yes }}
	}}
}}
{invalid}outcome = {{
	header = JOURNAL_ENTRY_TIMEOUT
	effect_header = JOURNAL_ENTRY_ON_TIMEOUT
	flags = {{ timeout }}
	conclusion_desc = JOURNAL_ENTRY_TIMEOUT_CONCLUSION_DESC
	effect = {{
		set_variable = {{ name = mca_wish_faltered value = flag:{k}_{t} }}
		trigger_event = {{ id = mca_wish.2 popup = yes }}
	}}
}}
timeout = {TIER_TIMEOUT[t]}
current_value = {{
	value = {w['metric']}
}}
goal_add_value = {{
{chr(10).join(chr(9) + l for l in w['goals'][t].split(chr(10)))}
}}
weight = 50
progressbar = yes"""
        years = TIER_TIMEOUT[t] // 365
        target = f"[GetPlayer.MakeScope.Var('mca_wish_target_{k}').GetValue|{UNIT[k][1]}]"
        m.je(f"je_mca_wish_{k}_{t}", f"{w['name']}: {TIER_NAME[t]}",
             f"{w['offer']} This is stage {t} of 3, and we have {years} years to make it happen.",
             f"{w['goal'][t]} Target: {target} {UNIT[k][0]}.", body, icon=w["icon"])

# ---------------------------------------------------------------- the draw
# Pick three different wishes without replacement: each pass of the loop can only
# pick a wish that is still available (not granted and not already on this letter),
# and the loop stops after three picks or when no wish is left.
any_available = "OR = {\n" + "".join(f"\t\tmca_wish_{k}_available = yes\n" for k in KEYS) + "\t}"
pick = "random_list = {\n" + "".join(
    f"\t10 = {{\n\t\ttrigger = {{ mca_wish_{k}_available = yes }}\n\t\tset_variable = mca_offer_{k}\n\t}}\n" for k in KEYS) + "}"
draw = ("set_local_variable = { name = mca_wish_offers value = 0 }\n"
        "while = {\n"
        "\tlimit = {\n"
        "\t\tlocal_var:mca_wish_offers < 3\n"
        "\t\t" + any_available.replace("\n", "\n\t") + "\n"
        "\t}\n"
        "\t" + pick.replace("\n", "\n\t") + "\n"
        "\tchange_local_variable = { name = mca_wish_offers add = 1 }\n"
        "}\n")
clear = "".join(f"remove_variable = mca_offer_{k}\n" for k in KEYS)
opts = []
for i, w in enumerate(W, 1):
    k = w["key"]
    m.L(f"mca_wish_{k}_offer_tt", w["offer"])
    # The whole road at a glance: the three stages and the two Miracle endings
    for t in (1, 2, 3):
        m.L(f"mca_wish_{k}_goal_{t}", w["goal"][t])
    m.L(f"mca_wish_{k}_path_tt", "$mca_wish_path_lead$\n" + "\n".join(
        f"$mca_wish_tier_{t}$: $mca_wish_{k}_goal_{t}$" for t in (1, 2, 3)) +
        f"\n$mca_wish_path_end$ $mca_wish_{k}_end_a$ / $mca_wish_{k}_end_b$")
    opts.append(dict(key=k, text=f"{w['name']}.", trigger=f"has_variable = mca_offer_{k}", effect=f"""
custom_tooltip = mca_wish_{k}_offer_tt
custom_tooltip = mca_wish_{k}_path_tt
set_variable = mca_wish_active
set_variable = {{ name = mca_wish_current value = flag:{k} }}
add_journal_entry = {{ type = je_mca_wish_{k}_1 }}
mca_cheer_5 = yes
"""))
opts.append(dict(key="z", default=True, text="Not this year. We will write to Santa again next Christmas.",
                 effect="custom_tooltip = mca_wish_later_tt"))
m.L("mca_wish_later_tt", "Austin will write a new wishlist next Christmas.")
for t in (1, 2, 3):
    m.L(f"mca_wish_tier_{t}", TIER_NAME[t])
m.L("mca_wish_path_lead", "Three stages, each with its own deadline (10, 15 and 20 years) and a gift when it is done:")
m.L("mca_wish_path_end", "Christmas Miracle endings, pick one:")
m.L("mca_wish_hover_hint", "Point at a wish to see all three of its stages and both of its Christmas Miracle endings.")
m.event(1, "Austin's Letter to Santa",
        "",
        "\"Dear Santa, this year I would like...\"",
        opts, "unspecific_signed_contract", icon="event_default.dds",
        descs=[("mca_is_christmas_month = yes",
                "By the light of the Christmas candles, Austin has written his letter to Santa. It is not a list of toys. It is a list of what he wants for the whole nation, and the government has been asked to choose one wish to make come true.\n\nEach wish is a long road with three stages. When one is granted, Austin will write a new letter next Christmas. A granted wish is never offered again.\n\n$mca_wish_hover_hint$"),
               (None,
                "Austin could not wait for December. With snow still on the ground from the winter, he has written his very first letter to Santa. It is not a list of toys. It is a list of what he wants for the whole nation, and the government has been asked to choose one wish to make come true.\n\nEach wish is a long road with three stages. When one is granted, Austin will write a new letter next Christmas. A granted wish is never offered again.\n\n$mca_wish_hover_hint$")],
        trigger="is_player = yes\nNOT = { has_variable = mca_wish_active }",
        immediate=clear + draw, after=clear)

# ---------------------------------------------------------------- reward events
for i, w in enumerate(W, 1):
    k = w["key"]
    for t in (1, 2, 3):
        eid = i * 10 + t
        opts = []
        for n, r in enumerate(w["rewards"][t]):
            if t < 3:
                text, types = r
                mk = m.mod(f"mca_wish_{k}_{t}_{'ab'[n]}", f"{w['name']}: {text.rstrip('.')}",
                           f"A gift from Austin's Christmas wish, stage {t}.", "modifier_statue_positive.dds", **types)
                eff = f"add_modifier = {{ name = {mk} months = {TIER_MONTHS[t]} }}\n{TIER_CHEER[t]} = yes"
                opts.append(dict(text=text, effect=eff))
            else:
                title, desc, types, ig = r
                mk = m.mod(f"mca_wish_{k}_end_{'ab'[n]}", title, desc, "modifier_statue_positive.dds", **types)
                eff = (f"add_modifier = {{ name = {mk} }}\n"
                       f"if = {{ limit = {{ exists = ig:{ig} }} ig:{ig} = {{ add_modifier = {{ name = mca_ig_delighted months = 60 }} }} }}\n"
                       f"{TIER_CHEER[t]} = yes")
                if k == "giant" and n == 1:
                    eff += "\nif = { limit = { exists = var:mca_wish_giant } change_relations = { country = var:mca_wish_giant value = 50 } }"
                opts.append(dict(text=f"{title}.", effect=eff))
        if t < 3:
            after = f"add_journal_entry = {{ type = je_mca_wish_{k}_{t + 1} }}"
            m.L(f"mca_wish_next_tt_{k}_{t}", f"The next stage of {w['name']} begins.")
            for o in opts:
                o["effect"] += f"\ncustom_tooltip = mca_wish_next_tt_{k}_{t}"
            title = f"{w['name']}: {TIER_NAME[t]}"
            desc = (f"The first stage of Austin's wish is complete. Snow has settled on the rooftops of [ROOT.GetCountry.GetName], and the nation is closer to what Austin asked Santa for: {SHORT[k]}.\n\nThe road ahead is longer, and the winters colder. First, a gift to mark the milestone."
                    if t == 1 else
                    f"Deep in the winter, the second stage of Austin's wish is complete. [ROOT.GetCountry.GetName] has come further than anyone believed it could, and Austin's letter to Santa now hangs framed in the government offices.\n\nOne stage remains: the Christmas Miracle. First, a gift for the nation.")
            m.event(eid, title, desc, "Stage complete." if t == 1 else "Two stages done. One miracle to go.",
                    opts, w["video"], icon=w["icon"], after=after)
        else:
            after = f"""set_variable = mca_wish_done_{k}
set_variable = {{ name = mca_last_wish value = flag:{k} }}
remove_variable = mca_wish_active
remove_variable = mca_wish_current
if = {{ limit = {{ NOT = {{ has_variable = mca_wishes_granted }} }} set_variable = {{ name = mca_wishes_granted value = 0 }} }}
change_variable = {{ name = mca_wishes_granted add = 1 }}
if = {{
	limit = {{ var:mca_wishes_granted >= 3 NOT = {{ has_variable = mca_wish_granter }} }}
	set_variable = mca_wish_granter
	trigger_event = {{ id = mca_wish.3 days = 3 popup = yes }}
}}
if = {{
	limit = {{ var:mca_wishes_granted >= {len(W)} NOT = {{ has_variable = mca_wish_all }} }}
	set_variable = mca_wish_all
	trigger_event = {{ id = mca_wish.4 days = 5 popup = yes }}
}}"""
            # The same title under a key without dots, for text that includes it with $...$
            m.L(f"mca_wish_{k}_miracle_t", f"A Christmas Miracle: {w['name']}")
            m.L(f"mca_wish_done_tt_{k}", f"{w['name']} is granted for ever. Austin will write a new letter to Santa next Christmas.")
            for o in opts:
                o["effect"] += f"\ncustom_tooltip = mca_wish_done_tt_{k}"
            m.event(eid, f"A Christmas Miracle: {w['name']}",
                    f"It has taken many winters, but Austin's wish has come true. On Christmas Eve the whole of [ROOT.GetCountry.GetName] gathers to celebrate what the nation has built, and the newspapers print Austin's old letter to Santa on their front pages.\n\nOne last question remains: what kind of miracle will history remember? Both choices are permanent.",
                    "\"Wishes do come true, if you work at them every single day.\"",
                    opts, w["video"], icon=w["icon"], after=after, portrait=True, album=("option", "end"))

# ---------------------------------------------------------------- faltered (timeout)
retry = "\n".join(
    f"if = {{ limit = {{ var:mca_wish_faltered = flag:{w['key']}_{t} }} add_journal_entry = {{ type = je_mca_wish_{w['key']}_{t} }} }}"
    for w in W for t in (1, 2, 3))
m.mod("mca_wish_delayed", "A Wish Delayed", "The nation failed to make Austin's wish come true in time. People are disappointed, but not ready to give up.",
      "modifier_statue_negative.dds", country_legitimacy_base_add=-5)
m.L("mca_wish_retry_tt", "The same stage of the wish starts again, with a new deadline.")
m.L("mca_wish_abandon_tt", "This wish is set aside. Austin will write a new letter to Santa next Christmas.")
m.event(2, "A Wish Left Under the Tree",
        "The deadline has passed and Austin's wish has not come true. The stocking hangs empty by the fire, and the opposition newspapers have noticed.\n\nWe can hang the stocking up again and keep trying, or let this wish go and ask Santa for something else next Christmas.",
        "Not every wish comes true the first time.",
        [dict(text="Hang the stocking again. We will not give up.", effect="custom_tooltip = mca_wish_retry_tt\nadd_modifier = { name = mca_wish_delayed months = 24 }\n" + retry),
         dict(text="Let this wish go.", effect="custom_tooltip = mca_wish_abandon_tt\nremove_variable = mca_wish_active\nremove_variable = mca_wish_current\nmca_cheer_minus_5 = yes")],
        "europenorthamerica_rich_and_poor", icon="event_default.dds", after="remove_variable = mca_wish_faltered")

# ---------------------------------------------------------------- milestones
m.mod("mca_wish_granter", "The Wish-Granter", "Three of Austin's Christmas wishes have come true. The nation has learned that its wishes are really plans.",
      "modifier_statue_positive.dds", country_prestige_add=20, country_legitimacy_base_add=5)
m.event(3, "The Wish-Granter",
        "Three of Austin's wishes have come true. Foreign visitors have started to call [ROOT.GetCountry.GetName] the nation where wishes are granted, and Austin has started to write longer letters to Santa.",
        "\"Three down. Austin has a long list.\"",
        [dict(text="Let us see what Austin wishes for next.", effect="add_modifier = { name = mca_wish_granter }\nmca_cheer_20 = yes")],
        "unspecific_world_fair", portrait=True)
m.mod("mca_wish_everything", "Every Wish Come True", "All of Austin's Christmas wishes have come true. There is nothing left to ask Santa for.",
      "modifier_statue_positive.dds", country_prestige_add=50, country_legitimacy_base_add=10, country_influence_add=15)
m.event(4, "Every Wish Come True",
        "It has never happened before and may never happen again: every one of Austin's Christmas wishes has come true. Santa, it is said, has written back for the first time, and his letter has only four words: MERRY CHRISTMAS, AUSTIN. WELL DONE.",
        "There is nothing left to wish for.",
        [dict(text="Merry Christmas, Austin!", effect="add_modifier = { name = mca_wish_everything }\nmca_cheer_25 = yes")],
        "unspecific_world_fair", portrait=True)
m.event(5, "The Grinch Is Gone",
        "The country Austin set out to overtake no longer exists. The wish to topple the Grinch cannot be completed, but the nation has grown stronger chasing it.",
        "You cannot topple a Grinch that is already gone.",
        [dict(text="Then Austin will need a new wish.", effect="remove_variable = mca_wish_active\nremove_variable = mca_wish_current\nremove_variable = mca_wish_giant\nadd_modifier = { name = mca_wish_giant_1_a months = 60 }")],
        "europenorthamerica_capitalists_meeting", icon="event_scales.dds")
