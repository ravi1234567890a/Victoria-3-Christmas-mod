"""Christmases That Changed History: an alternate-history chain from 1840 to 1936.

One turning point per era, each met at Christmas. Early choices change the
options and outcomes of later ones (the railway choice of the 1840s decides
what happens in 1873, the exhibition decides the electric city, and so on).
Every choice adds to one of five doctrines; in the 1930s the strongest one
becomes the Austin Doctrine, the nation's permanent legacy.
"""
from mcalib import Module

m = Module("mca_history", "mca_hist")

DOCS = ["liberty", "order", "industry", "trade", "peace"]
m.effects.append("""# Adds 1 to the doctrine tally $DOCTRINE$ (liberty, order, industry, trade or peace)
mca_hist_add = {
	if = { limit = { NOT = { has_variable = mca_doc_$DOCTRINE$ } } set_variable = { name = mca_doc_$DOCTRINE$ value = 0 } }
	change_variable = { name = mca_doc_$DOCTRINE$ add = 1 }
}
""")
m.L("mca_hist_tt_liberty", "The Austin Doctrine leans toward liberty.")
m.L("mca_hist_tt_order", "The Austin Doctrine leans toward order.")
m.L("mca_hist_tt_industry", "The Austin Doctrine leans toward industry.")
m.L("mca_hist_tt_trade", "The Austin Doctrine leans toward trade.")
m.L("mca_hist_tt_peace", "The Austin Doctrine leans toward peace.")

def doc(d):
    return f"custom_tooltip = mca_hist_tt_{d}\nmca_hist_add = {{ DOCTRINE = {d} }}"

def ig(name, kind="pleased", mo=36):
    return f"if = {{ limit = {{ exists = ig:{name} }} ig:{name} = {{ add_modifier = {{ name = mca_ig_{kind} months = {mo} }} }} }}"

m.values.append("""mca_hist_cost = {
	value = gdp
	multiply = -0.01
}
mca_hist_cost_big = {
	value = gdp
	multiply = -0.02
}
""")

TP = []  # (eid, start_year, end_year)

def tp(eid, start, end, title, desc, flavor, opts, video, icon="event_default.dds", descs=None):
    TP.append((eid, start, end))
    m.event(eid, title, desc, flavor, opts, video, icon=icon, descs=descs,
            trigger=f"is_player = yes\nNOT = {{ has_variable = mca_hist_{eid}_done }}",
            immediate=f"set_variable = mca_hist_{eid}_done")

def mod(k, name, desc, icon="modifier_statue_positive.dds", **t):
    return m.mod(k, name, desc, icon, **t)

# 1840s ---------------------------------------------------------------
mod("mca_hist_rail_state", "The State Christmas Railway", "The government built the first great railway itself, and runs the Christmas trains at a loss.", state_infrastructure_add=3, country_bureaucracy_add=-25)
mod("mca_hist_rail_private", "The Chartered Railway Companies", "Private companies with state charters are racing to lay track before the next Christmas.", country_construction_add=10)
tp(10, 1840, 1850, "The Christmas Railway",
   "This Christmas, the first trains are carrying families home for the holidays, and the whole country is asking the same question: who should build the railways of the future? The state could build them as public works. Or the government could hand out charters to private companies and let them race each other.\n\nAustin suspects this choice will matter for the rest of the century.",
   "The first Christmas train left the capital at dawn, with a fir tree tied to the engine.",
   [dict(text="The state will build the railways.", effect="set_variable = { name = mca_hist_rail value = flag:state }\nadd_modifier = { name = mca_hist_rail_state months = 360 }\n" + doc("order")),
    dict(text="Charter private companies and let them compete.", effect="set_variable = { name = mca_hist_rail value = flag:private }\nadd_modifier = { name = mca_hist_rail_private months = 360 }\n" + ig("ig_industrialists") + "\n" + doc("industry"))],
   "unspecific_trains", "event_industry.dds")

# 1848 ----------------------------------------------------------------
mod("mca_hist_1848_reform", "The Christmas Constitution", "In the year of revolutions, we chose reform.", country_legitimacy_base_add=10, country_law_enactment_success_add=0.05)
mod("mca_hist_1848_order", "The Iron Winter", "In the year of revolutions, we chose order.", country_authority_add=75)
mod("mca_hist_1848_concord", "The Christmas Concord", "In the year of revolutions, we brought every faction to the same Christmas table.", country_legitimacy_base_add=5, country_radicals_from_legitimacy_mult=-0.15)
tp(11, 1848, 1853, "The Winter of Revolutions",
   "It has been a year of revolutions across the world. Barricades went up in great capitals, crowns were lost, and constitutions were written in a week. As the snow falls, our own streets are full of meetings and pamphlets. The government cannot do nothing.",
   "\"A spectre is haunting Christmas.\"",
   [dict(text="Grant a constitution, as a Christmas gift to the people.", effect="set_variable = mca_hist_1848_reformed\nadd_modifier = { name = mca_hist_1848_reform months = 360 }\n" + ig("ig_intelligentsia") + "\n" + ig("ig_landowners", "displeased") + "\n" + doc("liberty")),
    dict(text="Close the clubs and arrest the agitators.", effect="add_modifier = { name = mca_hist_1848_order months = 240 }\n" + ig("ig_landowners") + "\n" + ig("ig_intelligentsia", "furious") + "\n" + doc("order")),
    dict(text="Invite every faction to a Christmas dinner and make a deal.", effect="add_modifier = { name = mca_hist_1848_concord months = 240 }\n" + doc("peace"))],
   "europenorthamerica_springtime_of_nations", "event_protest.dds")

# 1850s ---------------------------------------------------------------
mod("mca_hist_exhibition", "Our Crystal Christmas Exhibition", "The whole world came to see our winter exhibition of industry and art.", country_prestige_add=25, building_throughput_add=0.02)
mod("mca_hist_exhibition_small", "A Modest Winter Fair", "We sent our best goods to other countries' exhibitions instead.", country_influence_add=15)
tp(12, 1851, 1859, "A Crystal Christmas Exhibition",
   "Across the world, nations are holding great exhibitions in halls of iron and glass, showing off their machines and their manufactures. Austin wants ours to be the most spectacular of all, and to open it at Christmas, with the whole glass hall lit by candles.",
   "\"A palace made of glass, full of everything we can make.\"",
   [dict(text="Build the crystal hall, whatever it costs.", effect="add_treasury = mca_hist_cost_big\nset_variable = mca_hist_exhibition_held\nadd_modifier = { name = mca_hist_exhibition months = 360 }\n" + doc("industry")),
    dict(text="Let the railway companies pay for it.", trigger="has_variable = mca_hist_rail\nvar:mca_hist_rail = flag:private",
         effect="set_variable = mca_hist_exhibition_held\nadd_modifier = { name = mca_hist_exhibition months = 360 }\n" + ig("ig_industrialists", "displeased", 24) + "\n" + doc("industry")),
    dict(text="Send our exhibitors abroad instead.", effect="add_modifier = { name = mca_hist_exhibition_small months = 240 }\n" + doc("trade"))],
   "unspecific_world_fair", "event_industry.dds")

# 1860s ---------------------------------------------------------------
mod("mca_hist_steel_import", "Foreign Steel Masters", "We hired the world's best steelmakers to build our mills.", building_throughput_add=0.03, country_tech_spread_mult=0.1)
mod("mca_hist_steel_home", "Homegrown Steel", "Our own engineers taught themselves to make steel, slowly but surely.", country_weekly_innovation_mult=0.1, country_prestige_add=10)
tp(13, 1860, 1870, "The Steel Christmas",
   "New methods of making steel are changing the world: rails that do not crack in the frost, bridges that span great rivers, ships that do not rust. Our ironmasters are behind. We can hire foreign experts to build modern mills at once, or train our own engineers and build them ourselves.",
   "Christmas presents this year: steel skates, steel sleds and steel toy trains.",
   [dict(text="Hire the foreign experts.", effect="add_treasury = mca_hist_cost\nadd_modifier = { name = mca_hist_steel_import months = 360 }\n" + doc("trade")),
    dict(text="Train our own engineers.", effect="add_modifier = { name = mca_hist_steel_home months = 360 }\n" + doc("industry"))],
   "unspecific_gears_pistons", "event_industry.dds")

# 1873 ----------------------------------------------------------------
mod("mca_hist_73_state_steady", "The State Railways Held", "When the speculators crashed, the state railways kept running and kept people employed.", country_legitimacy_base_add=10)
mod("mca_hist_73_rescue", "The Railway Rescue", "We rescued the failing railway companies with public money.", country_legitimacy_base_add=-5, state_infrastructure_add=2)
mod("mca_hist_73_crash", "The Railway Crash of '73", "The railway companies collapsed, and took the economy with them.", building_throughput_add=-0.03)
mod("mca_hist_73_spared", "Spared the Railway Crash", "Our railways were never a speculation, so the crash passed us by.", building_throughput_add=0.02)
tp(14, 1873, 1880, "The Long Winter of '73",
   "",
   "The year the speculators learned that trains run on coal, not on hope.",
   [dict(text="Rescue the railway companies.", trigger="has_variable = mca_hist_rail\nvar:mca_hist_rail = flag:private",
         effect="add_treasury = mca_hist_cost_big\nadd_modifier = { name = mca_hist_73_rescue months = 120 }\n" + ig("ig_industrialists") + "\n" + doc("order")),
    dict(text="Let them crash. The strong will survive.", trigger="has_variable = mca_hist_rail\nvar:mca_hist_rail = flag:private",
         effect="add_modifier = { name = mca_hist_73_crash months = 60 }\nif = { limit = { NOT = { has_variable = mca_cycle_off } } mca_cycle_set_phase = { PHASE = 5 } trigger_event = { id = mca_cycle.15 days = 7 popup = yes } }\n" + doc("trade")),
    dict(text="Our state railways will carry us through.", trigger="has_variable = mca_hist_rail\nvar:mca_hist_rail = flag:state",
         effect="add_modifier = { name = mca_hist_73_state_steady months = 120 }\n" + doc("order")),
    dict(text="Lucky us.", trigger="NOT = { has_variable = mca_hist_rail }",
         effect="add_modifier = { name = mca_hist_73_spared months = 60 }\n" + doc("peace"))],
   "europenorthamerica_rich_and_poor", "event_protest.dds",
   descs=[("has_variable = mca_hist_rail\nvar:mca_hist_rail = flag:private",
           "A generation ago we chose to let private companies build our railways. They built too fast and borrowed too much, and this winter the bill has come due. Railway shares are collapsing, the banks that lent to them are failing, and the newspapers are calling it the Long Winter.\n\nThe railway companies are begging for a rescue."),
          ("has_variable = mca_hist_rail\nvar:mca_hist_rail = flag:state",
           "A great railway crash is sweeping the world this winter, as private railway companies everywhere collapse under their debts. A generation ago we chose to build our railways as public works, and our trains are still running, at a loss but on time.\n\nForeign newspapers are asking how we did it."),
          (None,
           "A great railway crash is sweeping the world this winter, as private railway companies collapse under their debts. Our own railways were never much of a speculation, and the crash seems to be passing us by.")])

# 1880s ---------------------------------------------------------------
mod("mca_hist_lights_city", "The City of Christmas Lights", "Our capital is lit by electricity every winter night, and the world comes to see it.", country_prestige_add=25, country_influence_add=10)
mod("mca_hist_lights_factories", "The Electric Factories", "Electric light and power keep our factories running through the long winter nights.", building_throughput_add=0.04)
mod("mca_hist_lights_expo", "The Electrical Exhibition", "Our second great exhibition showed the world the electric future.", country_prestige_add=20, country_weekly_innovation_mult=0.1)
tp(15, 1880, 1890, "The Electric Christmas City",
   "Electric light has arrived. In a few streets of the capital, the new lamps burn all night, and on Christmas Eve crowds gather just to look at them. Austin wants to light the whole city for Christmas. The industrialists want the power for their factories first.",
   "\"Let there be light, and let it be electric.\"",
   [dict(text="Light up the whole capital for Christmas.", effect="add_treasury = mca_hist_cost\nadd_modifier = { name = mca_hist_lights_city months = 360 }\nmca_cheer_10 = yes\n" + doc("liberty")),
    dict(text="Power the factories first.", effect="add_modifier = { name = mca_hist_lights_factories months = 360 }\n" + ig("ig_industrialists") + "\n" + doc("industry")),
    dict(text="Hold an electrical exhibition in our old crystal hall.", trigger="has_variable = mca_hist_exhibition_held",
         effect="add_modifier = { name = mca_hist_lights_expo months = 360 }\n" + doc("industry") + "\n" + doc("trade"))],
   "unspecific_world_fair", "event_industry.dds")

# 1890s ---------------------------------------------------------------
mod("mca_hist_open_markets", "The Open Christmas Markets", "We threw open our markets to the world.", building_throughput_add=0.02, country_influence_add=20)
mod("mca_hist_tariff_wall", "The Tariff Wall", "Our industries grow behind high tariffs.", country_construction_add=10)
mod("mca_hist_imperial_trade", "Christmas Trade Within the Family", "We trade most with our subjects and friends.", country_leverage_generation_mult=0.15, country_influence_add=15)
tp(16, 1890, 1900, "Christmas Markets of the World",
   "Steamships and railways have made the world one great Christmas market. Cheap grain, cloth and toys are arriving from every continent. Our merchants want free trade. Our factory owners want tariffs. Our diplomats want something in between.",
   "\"The whole world's presents, at the whole world's prices.\"",
   [dict(text="Free trade with everyone.", effect="add_modifier = { name = mca_hist_open_markets months = 360 }\nif = { limit = { has_law = law_type:law_free_trade } add_modifier = { name = mca_ledger_markets months = 120 } }\n" + ig("ig_petty_bourgeoisie") + "\n" + doc("trade")),
    dict(text="Build a tariff wall.", effect="add_modifier = { name = mca_hist_tariff_wall months = 360 }\nif = { limit = { has_law = law_type:law_protectionism } add_modifier = { name = mca_ledger_steady months = 120 } }\n" + ig("ig_industrialists") + "\n" + doc("industry")),
    dict(text="Trade first with our friends.", effect="add_modifier = { name = mca_hist_imperial_trade months = 360 }\n" + doc("peace"))],
   "unspecific_steam_ship", "event_trade.dds")

# 1900s ---------------------------------------------------------------
mod("mca_hist_roads", "The Motor Roads", "Paved roads for motor sleighs now cross the country.", state_infrastructure_add=3, goods_output_automobiles_mult=0.1)
mod("mca_hist_rails_kept", "Rails Before Roads", "We kept faith with our railways.", state_infrastructure_add=2, country_legitimacy_base_add=5)
tp(17, 1900, 1910, "The Motor Sleigh",
   "The automobile has arrived: a carriage without horses that can drive through snow if the roads are good enough. Austin bought one and drove it to the Christmas market, scattering pigeons. Should the nation build roads for these machines, or stay loyal to the railways?",
   "\"Faster than a reindeer, louder than a brass band.\"",
   [dict(text="Pave the roads for the motor age.", effect="add_treasury = mca_hist_cost\nadd_modifier = { name = mca_hist_roads months = 360 }\n" + doc("industry")),
    dict(text="Stay loyal to the state railways.", trigger="has_variable = mca_hist_rail\nvar:mca_hist_rail = flag:state",
         effect="add_modifier = { name = mca_hist_rails_kept months = 360 }\n" + doc("order")),
    dict(text="Let private companies build toll roads.", effect="add_modifier = { name = mca_hist_rail_private months = 120 }\n" + doc("trade"))],
   "unspecific_automobile", "event_industry.dds")

# 1910s ---------------------------------------------------------------
mod("mca_hist_armaments", "The Arsenal Christmas", "We spent the last Christmas of peace building guns.", unit_offense_mult=0.1, unit_defense_mult=0.05)
mod("mca_hist_peace_league", "The Christmas Peace League", "We led the nations that tried to keep the peace.", country_infamy_decay_mult=0.3, country_influence_add=30)
mod("mca_hist_peace_league_strong", "The Christmas Peace League", "We led the nations that tried to keep the peace, and our long record of reform gave us the standing to do it.", country_infamy_decay_mult=0.4, country_influence_add=40, country_prestige_add=15)
mod("mca_hist_neutral", "Snowbound Neutrality", "We meant to stay out of it, whatever came.", country_legitimacy_base_add=5, country_war_support_casualties_mult=0.1)
tp(18, 1910, 1919, "The Last Christmas of Peace",
   "The great powers have spent years building fleets and armies, and every newspaper says a terrible war is coming. This may be the last peaceful Christmas for a long time. The government must decide how to spend it.",
   "\"Everyone says it will be over by Christmas. Nobody says which one.\"",
   [dict(text="Arm. If war comes, we will be ready.", effect="add_modifier = { name = mca_hist_armaments months = 240 }\n" + ig("ig_armed_forces") + "\n" + doc("order")),
    dict(text="Found a league of nations for peace.", trigger="NOT = { has_variable = mca_hist_1848_reformed }",
         effect="add_modifier = { name = mca_hist_peace_league months = 240 }\n" + doc("peace")),
    dict(text="Found a league for peace, on our long record of reform.", trigger="has_variable = mca_hist_1848_reformed",
         effect="add_modifier = { name = mca_hist_peace_league_strong months = 240 }\n" + doc("peace") + "\n" + doc("liberty")),
    dict(text="Stay out of everyone's quarrels.", effect="add_modifier = { name = mca_hist_neutral months = 240 }\n" + doc("peace"))],
   "middleeast_battlefield_trenches", "event_military.dds")

# 1920s ---------------------------------------------------------------
mod("mca_hist_radio_state", "The National Christmas Broadcast", "Every Christmas the whole nation listens to the same voice on the wireless.", country_legitimacy_base_add=10, country_authority_add=50)
mod("mca_hist_radio_free", "A Hundred Christmas Stations", "Private wireless stations fill the winter evenings with music, news and advertising.", goods_output_radios_mult=0.1, country_weekly_innovation_mult=0.05)
tp(19, 1920, 1930, "Christmas on the Wireless",
   "For the first time, families can sit by the fire on Christmas Day and hear music and voices from the capital through a box on the mantelpiece. Who should own the airwaves: one national broadcaster, or anyone with a transmitter?",
   "\"And now, from the capital, a Christmas message to the nation.\"",
   [dict(text="One national broadcaster, with a Christmas address every year.", effect="add_modifier = { name = mca_hist_radio_state months = 240 }\n" + doc("order")),
    dict(text="Let a hundred stations bloom.", effect="add_modifier = { name = mca_hist_radio_free months = 240 }\n" + doc("liberty") + "\n" + doc("trade"))],
   "unspecific_airship", "event_newspaper.dds")

# 1930s: the Austin Doctrine -----------------------------------------
DOCNAME = {"liberty": ("The Austin Doctrine: Liberty", "Every great choice of the century was made for freedom.", dict(country_legitimacy_base_add=15, country_law_enactment_success_add=0.1, country_weekly_innovation_mult=0.1)),
           "order": ("The Austin Doctrine: Order", "Every great choice of the century was made for a strong and steady state.", dict(country_authority_add=100, country_legitimacy_base_add=10, country_bureaucracy_add=100)),
           "industry": ("The Austin Doctrine: Industry", "Every great choice of the century was made to build.", dict(building_throughput_add=0.04, country_construction_add=15)),
           "trade": ("The Austin Doctrine: Trade", "Every great choice of the century was made to open the world's markets.", dict(building_throughput_add=0.02, country_influence_add=25, country_minting_mult=0.15)),
           "peace": ("The Austin Doctrine: Peace", "Every great choice of the century was made to keep the peace.", dict(country_infamy_decay_mult=0.5, country_influence_add=25, country_prestige_add=20))}
for d, (name, desc, t) in DOCNAME.items():
    mod(f"mca_hist_doctrine_{d}", name, desc, **t)
def best(d):
    others = [o for o in DOCS if o != d]
    before = DOCS[:DOCS.index(d)]
    conds = [f"var:mca_doc_{d} {'>' if o in before else '>='} var:mca_doc_{o}" for o in others]
    return "\n".join(conds)

opts = []
descs = []
for d in DOCS:
    name = DOCNAME[d][0]
    opts.append(dict(key=d, text=f"{name}.", trigger=best(d), effect=f"add_modifier = {{ name = mca_hist_doctrine_{d} }}\nmca_cheer_25 = yes"))
    descs.append((best(d), {
        "liberty": "A century of Christmases is behind us. Historians have counted up the great choices the nation made: the constitutions, the free presses and the open airwaves. Again and again, [ROOT.GetCountry.GetName] chose freedom.",
        "order": "A century of Christmases is behind us. Historians have counted up the great choices the nation made: the state railways, the firm hand in the year of revolutions and the national broadcaster. Again and again, [ROOT.GetCountry.GetName] chose a strong and steady state.",
        "industry": "A century of Christmases is behind us. Historians have counted up the great choices the nation made: the railways, the steel mills, the electric factories and the motor roads. Again and again, [ROOT.GetCountry.GetName] chose to build.",
        "trade": "A century of Christmases is behind us. Historians have counted up the great choices the nation made: open markets, foreign experts and a world of trade. Again and again, [ROOT.GetCountry.GetName] chose to open its doors to the world.",
        "peace": "A century of Christmases is behind us. Historians have counted up the great choices the nation made: the Christmas dinners with old enemies, the league for peace and the quiet neutrality. Again and again, [ROOT.GetCountry.GetName] chose peace."}[d]
        + "\n\nAustin, older now but still wearing his scarlet coat, has been asked to give the idea a name. He calls it the Austin Doctrine, and it will guide the nation for the century to come."))
for o in opts:
    o["default"] = True  # exactly one doctrine option is ever valid
tp(20, 1930, 1937, "The Austin Doctrine", "", "\"A nation is the sum of its Christmases.\"", opts, "unspecific_world_fair", "event_default.dds", descs=descs)

# ------------------------------------------------------------ dispatcher: at most one turning point per Christmas
chain = "\n".join(
    f"{'if' if n == 0 else 'else_if'} = {{\n\tlimit = {{ game_date >= {s}.1.1 game_date < {e}.1.1 NOT = {{ has_variable = mca_hist_{eid}_done }} }}\n\ttrigger_event = {{ id = mca_hist.{eid} days = 19 popup = yes }}\n}}"
    for n, (eid, s, e) in enumerate(TP))
init = "".join(f"if = {{ limit = {{ NOT = {{ has_variable = mca_doc_{d} }} }} set_variable = {{ name = mca_doc_{d} value = 0 }} }}\n" for d in DOCS)
m.event(1, "", "", "", [], "", hidden=True, trigger="is_player = yes", immediate=init + chain)
