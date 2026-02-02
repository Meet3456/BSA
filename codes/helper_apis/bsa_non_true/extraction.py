def extract_info_from_json(data: dict):

    out = {
        "name": [],
        "current_directorships": [],
        "previous_directorships": [],
        "current_secretaryships": [],
        "previous_secretaryships": []
    }

    #Name
    name_parts = data.get("DirectorDetails", {}).get("Name", {})
    full_name = ' '.join(filter(None, [name_parts.get("Forename"), name_parts.get("Surname")]))
    if full_name:
        out["name"].append(full_name)

    #Directorships
    directorships = data.get("Directorships", {})
    for entry in directorships.get("CurrentDirector", []):
        company = entry.get("CommercialDetail", {}).get("Name")
        if company:
            out["current_directorships"].append(company)

    for entry in directorships.get("CurrentDissolvedDirector", []):
        company = entry.get("CommercialDetail", {}).get("Name")
        if company:
            out["previous_directorships"].append(company)

    for entry in directorships.get("PreviousDirector", []):
        company = entry.get("CommercialDetail", {}).get("Name")
        if company:
            out["previous_directorships"].append(company)

    #Secretaryships
    secretaryships = data.get("Secretaryships", {})
    for entry in secretaryships.get("CurrentSecretary", []):
        company = entry.get("CommercialDetail", {}).get("Name")
        if company:
            out["current_secretaryships"].append(company)

    for entry in secretaryships.get("PreviousSecretary", []):
        company = entry.get("CommercialDetail", {}).get("Name")
        if company:
            out["previous_secretaryships"].append(company)

    return out



def create_non_true_list(non_true_dict):
    keywords = []

    for value_list in non_true_dict.values():
        for entry in value_list:
            if entry:
                keywords.append(entry.strip())
    return keywords



def extract_non_true_main(json_list):

    non_true_main_list = []

    for json_dict in json_list:
        non_true_dict = extract_info_from_json(json_dict)
        non_true_list = create_non_true_list(non_true_dict)
        non_true_main_list.extend(non_true_list)
    return non_true_main_list