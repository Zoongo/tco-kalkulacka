import aiTokens
from openai import OpenAI
import json

### Based on ZIP/PSC returns population of inhibitants and name of the village or town
def getInhabitants (psc: str) -> [int, str]:
    client = OpenAI(api_key=aiTokens.tokenOpenAi)
    prompt = f"""
        Zjisti počet obyvatel obce podle českého PSČ: {psc}. Pocet obyvatel uloz do promenne cislo_obyvatel. Nazev obce uloz do promenne nazev_obce
        Odpověz pouze jako čistý JSON bez komentářů, bez textu navíc.
        Formát:
        {{
            "obec": "název_obce",
            "populace": cislo_obyvatel
        }}
    """
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        response_format={"type": "json_object"}
    )
    odpoved_text = response.choices[0].message.content.strip()
    data = json.loads(odpoved_text)
    return int(data["populace"]), data["obec"]




###Odhadni pojištění pro dům, plocha 150 m2, přízemí + 1 nadzemní podlaží, hodnota 15000000, lokalita 74285, základní rizika a pojištění domácnosti. Vrať pouze nejnižší a nejvyšší hodnotu roční pojistky v korunách. Nejnizsi hodnotu uloz do promenne minimum, Nejvyssi hodnotu do promenne maximum. Odpověz pouze jako čistý JSON bez komentářů, bez textu navíc. Formát: {{ "minimum": minimum, "maximum": maximum }}
###Odhadni roční cenu pojištění pro rodinný dům o podlahové ploše 150 m², dispozice: přízemí + 1 nadzemní podlaží, pojistná hodnota 15 000 000 Kč, lokalita 74285. Zahrň základní rizika i pojištění domácnosti. Výsledek vrať jako čistý JSON bez komentářů a bez textu navíc, ve formátu:{ "minimum": number, "maximum": number }
