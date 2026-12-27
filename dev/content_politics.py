"""The Winter of Discontent: political crises that grow out of the country's real politics.

Each New Year there is a chance that one crisis breaks out. Which ones can
happen depends on which interest groups are powerful, whether a law is being
enacted, how radical the people are and how the Winter Economy is doing.
"""
from mcalib import Module

m = Module("mca_politics", "mca_winter")

def ig(name, kind="pleased", mo=24):
    return f"if = {{ limit = {{ exists = ig:{name} }} ig:{name} = {{ add_modifier = {{ name = mca_ig_{kind} months = {mo} }} }} }}"

def powerful(name):
    return f"exists = ig:{name}\nig:{name} = {{ is_powerful = yes }}"

m.values.append("""mca_winter_cost_half = {
	value = gdp
	multiply = -0.005
}
mca_winter_cost_one = {
	value = gdp
	multiply = -0.01
}
""")

CRISES = []

def crisis(eid, cond, title, desc, flavor, opts, video, icon, cooldown=60):
    CRISES.append((eid, cond))
    trig = "is_player = yes" + (("\n" + cond) if cond else "")
    m.event(eid, title, desc, flavor, opts, video, icon=icon, trigger=trig, extra=f"cooldown = {{ months = {cooldown} }}")

m.mod("mca_winter_bonus_paid", "The Christmas Bonus", "Workers won their Christmas bonus, and the factories pay for it.", "modifier_coins_positive.dds", state_standard_of_living_add=0.5, building_throughput_add=-0.01)
m.mod("mca_winter_strike_broken", "The Strike Was Broken", "Police broke the Christmas strike. The factories are open and the workers are bitter.", "modifier_fist_negative.dds", country_legitimacy_base_add=-5)
m.mod("mca_winter_mediation", "Christmas Mediation", "The government spent its authority bringing both sides to the table.", "modifier_documents_positive.dds", country_authority_add=-25)
crisis(10, powerful("ig_trade_unions"), "The Christmas Bonus Strike",
       "A week before Christmas, the dockers, railwaymen and factory hands of the capital have walked out together. Their demand is simple: a Christmas bonus, paid every year, by law. The factory owners say it would ruin them. The streets are full of strikers singing carols with new words.",
       "\"No bonus, no Christmas!\"",
       [dict(text="Give them the bonus.", effect="add_modifier = { name = mca_winter_bonus_paid months = 60 }\n" + ig("ig_trade_unions") + "\n" + ig("ig_industrialists", "displeased") + "\nmca_cheer_10 = yes"),
        dict(text="Send in the police.", effect="add_modifier = { name = mca_winter_strike_broken months = 24 }\n" + ig("ig_trade_unions", "furious") + "\n" + ig("ig_industrialists") + "\nmca_cheer_minus_10 = yes"),
        dict(text="Bring both sides to the table.", effect="add_modifier = { name = mca_winter_mediation months = 12 }")],
       "asia_union_leader", "event_protest.dds")

m.mod("mca_winter_scandal_purged", "The Coal Ration Purge", "The government sacked its own minister over the coal scandal. People were impressed.", "modifier_documents_positive.dds", country_legitimacy_base_add=5)
m.mod("mca_winter_scandal_exposed", "The Coal Ration Cover-Up", "The government tried to hide the coal scandal, and the newspapers found out.", "modifier_documents_negative.dds", country_legitimacy_base_add=-10)
m.L("mca_winter_coverup_tt", "There is an even chance the newspapers find out.")
crisis(11, "", "The Coal Ration Scandal",
       "A clerk in the Ministry of the Interior has come forward with proof: a minister has been selling the poor's winter coal rations to factory owners and pocketing the money. The minister is a close ally of the government.",
       "\"Somebody's stocking will be full of coal this year.\"",
       [dict(text="Sack him and prosecute.", effect="add_modifier = { name = mca_winter_scandal_purged months = 24 }"),
        dict(text="Bury the story.", effect="custom_tooltip = mca_winter_coverup_tt\nhidden_effect = { random_list = { 50 = { add_modifier = { name = mca_winter_scandal_exposed months = 24 } } 50 = { } } }")],
       "europenorthamerica_rich_and_poor", "event_newspaper.dds")

m.mod("mca_winter_snow_vote", "The Snowed-In Vote", "The government passed its bill while the opposition was stuck in the snow. Nobody thinks that was fair.", "modifier_documents_negative.dds", country_legitimacy_base_add=-5)
m.mod("mca_winter_fair_vote", "Waiting for the Thaw", "The government postponed its vote until every member could reach the chamber.", "modifier_documents_positive.dds", country_legitimacy_base_add=5)
crisis(12, "enacting_any_law = yes\nNOT = { mca_warm_christmas = yes }", "The Snowed-In Parliament",
       "A blizzard has buried the roads to the capital, and half the opposition members are stuck in country inns. The government's whips point out that the members who did make it are mostly ours. The bill could pass tonight.",
       "\"Democracy is what happens when the roads are clear.\"",
       [dict(text="Hold the vote tonight.", effect="add_law_progress = 0.15\nadd_modifier = { name = mca_winter_snow_vote months = 12 }"),
        dict(text="Wait for the thaw.", effect="add_law_progress = -0.05\nadd_modifier = { name = mca_winter_fair_vote months = 12 }")],
       "asia_politician_parliament_motion", "event_election.dds", 36)

m.mod("mca_winter_pardon", "The Christmas Pardon", "Political prisoners were freed at Christmas. Some of their friends have calmed down.", "modifier_documents_positive.dds", country_radicals_from_legitimacy_mult=-0.2)
m.mod("mca_winter_no_pardon", "No Pardons This Year", "The government refused the Christmas pardon, and made a point of it.", "modifier_documents_positive.dds", country_authority_add=25)
crisis(13, "radical_fraction = { value >= 0.1 }", "The Christmas Pardon Petition",
       "A petition with a hundred thousand signatures has been delivered to the government. It asks for an old Christmas custom: a pardon for political prisoners. The radicals say it would prove the government has a heart. The police say it would prove the government has no spine.",
       "Peace on earth, and goodwill to all prisoners?",
       [dict(text="Grant the Christmas pardon.", effect="add_modifier = { name = mca_winter_pardon months = 36 }\n" + ig("ig_intelligentsia") + "\n" + ig("ig_armed_forces", "displeased") + "\nmca_cheer_10 = yes"),
        dict(text="Refuse it.", effect="add_modifier = { name = mca_winter_no_pardon months = 12 }\n" + ig("ig_intelligentsia", "displeased"))],
       "unspecific_ruler_speaking_to_people", "event_protest.dds")

m.mod("mca_winter_officer_pay", "Winter Pay for the Officers", "The officer corps got its raise.", "modifier_rifle_positive.dds", unit_morale_recovery_mult=0.1)
m.mod("mca_winter_officers_rebuked", "The Officers Were Rebuked", "The government reminded the officers who is in charge.", "modifier_rifle_negative.dds", country_authority_add=25)
crisis(14, powerful("ig_armed_forces"), "The Officers' Winter Ball",
       "At the army's Winter Ball, a colonel climbed onto a table and gave a speech about the government's stinginess with the army. Half the officers cheered. The newspapers printed every word.",
       "\"The army marches on its stomach, and its stomach is empty.\"",
       [dict(text="Raise officers' pay.", effect="add_treasury = mca_winter_cost_half\nadd_modifier = { name = mca_winter_officer_pay months = 36 }\n" + ig("ig_armed_forces")),
        dict(text="Remind them who is in charge.", effect="add_modifier = { name = mca_winter_officers_rebuked months = 12 }\n" + ig("ig_armed_forces", "displeased"))],
       "unspecific_military_parade", "event_military.dds")

m.mod("mca_winter_holy_christmas", "A Holy Christmas", "The government sided with the church: Christmas is for prayer, not shopping.", "modifier_documents_positive.dds", country_legitimacy_base_add=5, goods_output_groceries_mult=-0.05)
m.mod("mca_winter_merry_commerce", "A Merry Commercial Christmas", "The government sided with the shopkeepers: Christmas is for everyone.", "modifier_coins_positive.dds", goods_output_groceries_mult=0.05, goods_output_furniture_mult=0.05)
crisis(15, powerful("ig_devout"), "Midnight Mass and the Marketplace",
       "From every pulpit this Advent, the clergy have denounced the Christmas shops, fairs and advertisements as an insult to the holy season. They want the government to close the shops on Christmas Eve and ban Christmas advertising. The shopkeepers are horrified.",
       "\"Whose Christmas is it, anyway?\"",
       [dict(text="Side with the church.", effect="add_modifier = { name = mca_winter_holy_christmas months = 36 }\n" + ig("ig_devout") + "\n" + ig("ig_petty_bourgeoisie", "displeased")),
        dict(text="Side with the shopkeepers.", effect="add_modifier = { name = mca_winter_merry_commerce months = 36 }\n" + ig("ig_petty_bourgeoisie") + "\n" + ig("ig_devout", "displeased")),
        dict(text="Close the shops only on Christmas Day itself.", effect="mca_cheer_5 = yes")],
       "southamerica_christianity", "event_default.dds")

crisis(16, powerful("ig_landowners") + "\nenacting_any_law = yes", "The Frost Fair Revolt",
       "The great landowners have left the capital for their country estates, and from there they have declared that they will vote against the government's bill. Their Frost Fair, held on a frozen lake, has turned into a rally against reform.",
       "\"The country gentlemen have gone skating, and taken their votes with them.\"",
       [dict(text="Buy their votes with a winter subsidy.", effect="add_treasury = mca_winter_cost_half\nadd_law_progress = 0.1\n" + ig("ig_landowners")),
        dict(text="Shame them in the newspapers.", effect="add_law_progress = 0.05\n" + ig("ig_landowners", "furious") + "\n" + ig("ig_intelligentsia")),
        dict(text="Let them skate. We will pass it without them.", effect=ig("ig_landowners", "displeased"))],
       "southamerica_aristocrats", "event_election.dds", 36)

m.mod("mca_winter_censored", "The Scrooge Cartoon Was Banned", "The government banned a cartoon. Everyone has now seen it.", "modifier_documents_negative.dds", country_authority_add=25, country_legitimacy_base_add=-3)
m.mod("mca_winter_good_humor", "A Government with a Sense of Humor", "The head of state laughed at the Scrooge cartoon, and people liked that.", "modifier_documents_positive.dds", country_legitimacy_base_add=5)
crisis(17, powerful("ig_intelligentsia"), "The Scrooge Cartoon",
       "The capital's leading satirical paper has published its Christmas issue. On the cover is a cartoon of the head of state as Ebenezer Scrooge, counting coins by a cold fireplace while the people freeze outside. Copies are selling faster than the printers can make them.",
       "\"Bah, humbug!\"",
       [dict(text="Ban the issue.", effect="add_modifier = { name = mca_winter_censored months = 24 }\n" + ig("ig_intelligentsia", "furious")),
        dict(text="Laugh, and buy a copy.", effect="add_modifier = { name = mca_winter_good_humor months = 24 }\nmca_cheer_10 = yes")],
       "middleeast_middleclass_cafe", "event_newspaper.dds")

m.mod("mca_winter_price_controls", "Christmas Price Controls", "The government has capped the price of bread and coal for the winter.", "modifier_coins_positive.dds", state_standard_of_living_add=0.5, building_throughput_add=-0.01)
m.mod("mca_winter_riots_put_down", "The Gingerbread Riots", "The riots were put down. The anger was not.", "modifier_fist_negative.dds", country_legitimacy_base_add=-5)
crisis(18, "has_variable = mca_cycle_phase\nvar:mca_cycle_phase >= 5", "The Bread and Gingerbread Riots",
       "With the economy frozen and prices still rising, crowds in the poorer districts have smashed bakery windows and carried off bread and Christmas gingerbread. The bakers want soldiers. The crowds want food.",
       "Hunger does not care what season it is.",
       [dict(text="Cap the price of bread and coal.", effect="add_modifier = { name = mca_winter_price_controls months = 12 }\n" + ig("ig_petty_bourgeoisie", "displeased") + "\nmca_cheer_5 = yes"),
        dict(text="Restore order.", effect="add_modifier = { name = mca_winter_riots_put_down months = 24 }\n" + ig("ig_trade_unions", "displeased")),
        dict(text="Feed the crowds at the state's expense.", effect="add_treasury = mca_winter_cost_one\nadd_modifier = { name = mca_cycle_soup months = 12 }")],
       "asia_poor_people_moving", "event_protest.dds", 36)

m.mod("mca_winter_rural_roads", "Snow Ploughs for the Villages", "The state now clears country roads as well as city streets.", "modifier_gear_positive.dds", state_infrastructure_add=2)
crisis(19, powerful("ig_rural_folk") + "\nNOT = { mca_warm_christmas = yes }", "The Villages Are Snowed In",
       "The cities have their streets cleared every morning, but the country roads have been buried for weeks. Farmers cannot reach market, doctors cannot reach the sick, and the villages are furious that their taxes pay for city snow ploughs.",
       "\"The snow falls on the village too.\"",
       [dict(text="Pay for snow ploughs in every district.", effect="add_treasury = mca_winter_cost_half\nadd_modifier = { name = mca_winter_rural_roads months = 60 }\n" + ig("ig_rural_folk")),
        dict(text="The villages must look after themselves.", effect=ig("ig_rural_folk", "displeased"))],
       "africa_prosperous_farm", "event_default.dds")

m.mod("mca_winter_austin_budget", "The Christmas Budget", "The Minister of Christmas got the budget he asked for.", "modifier_statue_positive.dds", country_prestige_add=10, state_standard_of_living_add=0.5)
crisis(20, "mca_austin_alive = yes", "Austin's Christmas Ultimatum",
       "Austin Tang has marched into the cabinet room with a list. He wants more money for Christmas: lights in every street, a tree in every square and a present for every child. If he does not get it, he says, he will resign and spend Christmas in the countryside sulking.",
       "\"He means it. He has packed a bag.\"",
       [dict(text="Give Austin his Christmas budget.", effect="add_treasury = mca_winter_cost_half\nadd_modifier = { name = mca_winter_austin_budget months = 12 }\nmca_cheer_15 = yes"),
        dict(text="Talk him round with a slice of cake.", effect="mca_cheer_5 = yes"),
        dict(text="Call his bluff.", effect="mca_cheer_minus_10 = yes")],
       "unspecific_politicians_arguing", "event_default.dds", 48)

# ------------------------------------------------------------ crises tied to specific laws
m.mod("mca_winter_lantern_march", "The Lantern March", "The government let the suffrage march reach the palace, and met its leaders.", "modifier_documents_positive.dds", country_legitimacy_base_add=5)
m.mod("mca_winter_march_dispersed", "The March Was Dispersed", "Police broke up the Christmas suffrage march. The photographs are everywhere.", "modifier_fist_negative.dds", country_authority_add=25, country_legitimacy_base_add=-5)
crisis(21, "OR = {\n\tis_enacting_law = law_type:law_universal_suffrage\n\tis_enacting_law = law_type:law_womens_suffrage\n}", "The Christmas Lantern March",
       "On the longest night of the year, thousands of people have marched through the snow to the palace carrying paper lanterns, each one with a name written on it: the name of someone who cannot vote. They are singing carols with new words about the suffrage bill now before the chamber.\n\nThe police chief wants to clear the square before midnight.",
       "\"A lantern for every voice that isn't heard.\"",
       [dict(text="Let them reach the palace, and meet their leaders.", effect="add_law_progress = 0.1\nadd_modifier = { name = mca_winter_lantern_march months = 24 }\n" + ig("ig_intelligentsia") + "\n" + ig("ig_landowners", "displeased") + "\nmca_cheer_10 = yes"),
        dict(text="Clear the square.", effect="add_law_progress = -0.1\nadd_modifier = { name = mca_winter_march_dispersed months = 24 }\n" + ig("ig_intelligentsia", "furious"))],
       "europenorthamerica_sufferage", "event_election.dds", 48)

m.mod("mca_winter_mill_children", "The Mill Children's Christmas", "The government closed the mills to children over Christmas, and the country noticed.", "modifier_documents_positive.dds", country_legitimacy_base_add=5)
crisis(22, "OR = {\n\tis_enacting_law = law_type:law_worker_protections\n\tis_enacting_law = law_type:law_restricted_child_labor\n\tis_enacting_law = law_type:law_compulsory_primary_school\n}", "The Mill Children's Christmas",
       "A newspaper has printed a photograph taken on Christmas Eve: a row of children, none older than ten, asleep against the looms of a cotton mill at midnight. The labor bill now before the chamber would stop it. The mill owners say the bill will close their mills.\n\nThe photograph is pinned up in every pub in the country.",
       "\"Some children wake up to presents. Some wake up to the factory whistle.\"",
       [dict(text="Close the mills to children over Christmas, by decree.", effect="add_law_progress = 0.1\nadd_modifier = { name = mca_winter_mill_children months = 24 }\n" + ig("ig_trade_unions") + "\n" + ig("ig_industrialists", "displeased") + "\nmca_cheer_10 = yes"),
        dict(text="Compensate the mill owners to win them over.", effect="add_treasury = mca_winter_cost_half\nadd_law_progress = 0.05\n" + ig("ig_industrialists")),
        dict(text="Let the bill take its course.", effect=ig("ig_trade_unions", "displeased"))],
       "southamerica_factory_opening", "event_industry.dds", 48)

m.mod("mca_winter_carol_allowed", "The Forbidden Carol", "The government let the banned carol be sung, and the country sang it.", "modifier_documents_positive.dds", country_legitimacy_base_add=5, country_authority_add=-25)
m.mod("mca_winter_carol_banned", "The Carol Stays Banned", "The censors kept the carol banned. People hum it in the street anyway.", "modifier_documents_negative.dds", country_authority_add=25, country_radicals_from_legitimacy_mult=0.1)
crisis(23, "OR = {\n\thas_law = law_type:law_censorship\n\thas_law = law_type:law_outlawed_dissent\n}", "The Forbidden Carol",
       "The censors have banned a new Christmas carol. It is about a king who sends soldiers to stop the shepherds visiting the manger, and everyone knows which government it means. Choirs all over the country have announced they will sing it at midnight mass anyway.",
       "\"You can ban the words. You cannot ban the tune.\"",
       [dict(text="Let the choirs sing.", effect="add_modifier = { name = mca_winter_carol_allowed months = 24 }\n" + ig("ig_intelligentsia") + "\nmca_cheer_10 = yes"),
        dict(text="Arrest the choirmasters.", effect="add_modifier = { name = mca_winter_carol_banned months = 24 }\n" + ig("ig_intelligentsia", "furious") + "\n" + ig("ig_devout", "displeased"))],
       "middleeast_police_breaking_door", "event_newspaper.dds", 48)

m.mod("mca_winter_serfs_feast", "The Christmas Feast for the Serfs", "The landlords were made to give their serfs a Christmas feast and a week of rest.", "modifier_documents_positive.dds", country_legitimacy_base_add=3)
crisis(24, "has_law = law_type:law_serfdom", "The Serfs' Christmas Petition",
       "Serfs from a hundred villages have walked to the capital through the snow with a petition. They do not ask for their freedom, not yet. They ask for an old custom that the landlords stopped keeping long ago: a Christmas feast, and a week without work.\n\nThe landlords say that if the serfs get a week this year, they will want a lifetime next year.",
       "\"First a week. Then a lifetime.\"",
       [dict(text="Make the landlords keep the old custom.", effect="add_modifier = { name = mca_winter_serfs_feast months = 36 }\n" + ig("ig_rural_folk") + "\n" + ig("ig_landowners", "displeased") + "\nmca_cheer_10 = yes"),
        dict(text="Send the petitioners home.", effect=ig("ig_rural_folk", "furious") + "\n" + ig("ig_landowners"))],
       "europenorthamerica_russian_serfs", "event_protest.dds", 60)

# ------------------------------------------------------------ dispatcher
pick = "random_list = {\n\t40 = { }\n" + "".join(
    (f"\t10 = {{\n\t\ttrigger = {{\n" + "".join(f"\t\t\t{l}\n" for l in cond.split("\n")) + "\t\t}\n" if cond else "\t10 = {\n")
    + f"\t\ttrigger_event = {{ id = mca_winter.{eid} days = 45 popup = yes }}\n\t}}\n"
    for eid, cond in CRISES) + "}\n"
m.event(1, "", "", "", [], "", hidden=True, trigger="is_player = yes", immediate=pick)
m.on_actions.append("""# Called from mca_yearly_pulse on New Year's Day
mca_politics_yearly = {
	events = {
		mca_winter.1
	}
}
""")
