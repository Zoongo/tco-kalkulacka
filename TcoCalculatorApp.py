import streamlit as st
import tcoDatatypes as td
import tcoMain
import sys
import io
import re

# Nastavení stránky na široký režim
st.set_page_config(layout="wide", page_title="TCO Kalkulačka")

st.title("TCO Kalkulačka ročních nákladů")

# Rozdělení na sloupce: Vstup (Vlevo - menší), Výstup (Vpravo - větší)
col_input, col_output = st.columns([1, 2])

# --- ČÁST PRO ZADÁVÁNÍ DAT (LEVÁ STRANA) ---
with col_input:
    st.header("Parametry nemovitosti")
    
    with st.form("parameters_form"):
        # Pomocná funkce pro získání názvů Enumů
        def get_enum_options(enum_class):
            return list(enum_class.__members__.keys())

        # Selectboxy pro Enumy
        cat_penb_name = st.selectbox("Kategorie PENB", get_enum_options(td.PENBcategory), index=1)
        prop_type_name = st.selectbox("Typ nemovitosti", get_enum_options(td.PropertyType), index=0)
        
        st.subheader("Energie")
        heat_energy_name = st.selectbox("Energie vytápění", get_enum_options(td.HeatingEnergy), index=0)
        warm_energy_name = st.selectbox("Energie ohřev vody", get_enum_options(td.HeatingEnergy), index=0)
        cook_energy_name = st.selectbox("Energie vaření", get_enum_options(td.HeatingEnergy), index=0)
        heat_type_name = st.selectbox("Typ vytápění", get_enum_options(td.HeatingType), index=3) 

        st.subheader("Rozměry a lidé")
        area_house = st.number_input("Plocha domu/bytu (m2)", value=150)
        area_land = st.number_input("Plocha pozemku (m2)", value=800)
        floors = st.number_input("Počet podlaží", value=2, min_value=1)
        people = st.number_input("Počet osob", value=4, min_value=1)

        st.subheader("Lokalita a cena")
        price = st.number_input("Cena nemovitosti (CZK)", value=12000000.0, step=100000.0)
        oldness = st.number_input("Stáří nemovitosti (let)", value=11)
        population = st.number_input("Počet obyvatel obce", value=2400)
        city = st.text_input("Název obce", value="Vřesina")

        submitted = st.form_submit_button("Vypočítat náklady")

# --- ZPRACOVÁNÍ A VÝSTUP (PRAVÁ STRANA) ---
with col_output:
    if submitted:
        st.header("Výsledek odhadu")
        
        # Převod stringů zpět na Enumy
        cat_penb = td.PENBcategory[cat_penb_name]
        prop_type = td.PropertyType[prop_type_name]
        heat_energy = td.HeatingEnergy[heat_energy_name]
        warm_energy = td.HeatingEnergy[warm_energy_name]
        cook_energy = td.HeatingEnergy[cook_energy_name]
        heat_type = td.HeatingType[heat_type_name]

        # Zachytávání stdout (protože původní kód používá print)
        captured_output = io.StringIO()
        original_stdout = sys.stdout
        sys.stdout = captured_output

        try:
            # Spuštění výpočtu z tcoMain
            tcoMain.annualCosts(
                categoryPENB=cat_penb,
                propertyType=prop_type,
                heatingEnergy=heat_energy,
                warmingEnergy=warm_energy,
                cookingEnergy=cook_energy,
                heatingType=heat_type,
                areaHouseFlat=int(area_house),
                areaLand=int(area_land),
                floors=int(floors),
                peopleNumber=int(people),
                propertyPrice=price,
                propertyOldness=int(oldness),
                population=population,
                city=city
            )
        except Exception as e:
            print(f"Chyba při výpočtu: {e}")
        finally:
            # Obnovení stdout
            sys.stdout = original_stdout

        # Získání textu
        raw_text = captured_output.getvalue()

        # Funkce pro konverzi ANSI kódů na HTML a zachování formátování
        def ansi_to_html(text):
            # Nahrazení červené barvy (\033[31m)
            text = text.replace("\033[31m", '<span style="color:red; font-weight:bold;">')
            # Nahrazení resetu barvy (\033[0m)
            text = text.replace("\033[0m", '</span>')
            # Odstranění ostatních ANSI kódů (pokud by tam nějaké zbyly)
            ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
            # Zde odstraníme jen ty, které jsme už nenahradili ručně (prevence smetí)
            # Ale protože jsme 31m a 0m nahradili stringem, regex je už nenajde.
            # Pro jistotu projedeme regexem zbytek, kdyby tam bylo něco jiného.
            text = ansi_escape.sub('', text)
            return text

        html_content = ansi_to_html(raw_text)
        
        # Obalení do divu s pre-wrap pro zachování mezer a řádků
        final_html = f"""
        <div style="
            background-color: #f8f9fa; 
            padding: 20px; 
            border-radius: 5px; 
            border: 1px solid #ddd; 
            font-family: 'Courier New', monospace; 
            white-space: pre-wrap; 
            font-size: 14px; 
            line-height: 1.5;
            color: #333;">{html_content}</div>
        """

        st.markdown(final_html, unsafe_allow_html=True)
    else:
        st.info("← Zadejte parametry ve formuláři vlevo a klikněte na 'Vypočítat náklady'.")
