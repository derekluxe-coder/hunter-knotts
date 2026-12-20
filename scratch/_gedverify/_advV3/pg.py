from gedcom.parser import Parser
from gedcom.element.individual import IndividualElement
p = Parser(); p.parse_file(r"record/hunter-knotts.ged", False)
for e in p.get_root_child_elements():
    if isinstance(e, IndividualElement) and e.get_pointer() in ("@P0151@","@P0152@"):
        print(e.get_pointer(), "name:", e.get_name(), "| death:", e.get_death_data(), "| death_year:", e.get_death_year())
