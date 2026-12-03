import drug_api
LABEL = "DailyMed (NLM)"
def configured(): return True
async def search(names, ings):
    terms = list(dict.fromkeys(ings + names[:2]))[:4]
    return await drug_api.dailymed_candidates(terms)
