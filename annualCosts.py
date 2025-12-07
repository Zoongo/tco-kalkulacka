import time
from http.cookiejar import user_domain_match

import tcoDatatypes as td

import pandas as pd
from openai.types.evals.run_retrieve_response import \
    DataSourceResponsesInputMessagesTemplateTemplateEvalItemContentOutputText

from tcoDatatypes import HeatingEnergy

### Common parameters
monthOfTheYear = 12                 ### Months of the year
daysOfTheYear = 365                 ### Days of the year
cwh = 1.163                         ### Specific heat capacity of water
### Property tax setup
flatAreaUnitPrice = 2               ### Unit rate of property tax for flats / in CZK per m2
houseAreaUnitPrice = 2              ### Unit rate of property tax for family houses / in CZK per m2
landAreaUnitPrice = 2               ### Unit rate of property tax for land / in CZK per m2
coeficientLocal = 1                 ### Local coeficient is set on the 1, we do not try to find it
taxCityExceptions = ['Františkovy Lázně', 'Mariánské Lázně', 'Luhačovice', 'Poděbrady']

### Mapping PENB description
mappingPENG = {
    'A': 'MIMOŘÁDNĚ ÚSPORNÁ',
    'B': 'VELMI ÚSPORNÁ',
    'C': 'ÚSPORNÁ',
    'D': 'MÉNĚ ÚSPORNÁ',
    'E': 'NEHOSPODÁRNÁ',
    'F': 'VELMI NEHOSPODÁRNÁ',
    'G': 'MIMOŘÁDNĚ NEHOSPODÁRNÁ'
}
### Other parameters setup
df = pd.DataFrame(columns=['key','minValue','maxValue','usedValue','unit','description'])
df.loc[len(df)] = ['dailyHotWaterConsumption',40.0,120.0,90.0, 'litru za den','Denní spotřeba teplé vody na osobu a den']
df.loc[len(df)] = ['dailyNormalWaterConsumption',5.0,40.0,20.0, 'litru za den','Denní spotřeba pitné vody na osobu a den']
df.loc[len(df)] = ['dailyElectricityConsumption',2.0,5.0,3.0, 'kWh za den','Denní spotřeba elektřiny k jiným účelům než je vytápění a vaření']
df.loc[len(df)] = ['tempMin',5.0,15.0,10.0, 'stupně C','Výchozí teplota teplé vody']
df.loc[len(df)] = ['tempMax',55.0,75.0,60.0, 'stupně C','Cílová teplota na kterou je ohřívána teplá voda']
df.loc[len(df)] = ['heatingDaysOfTheYear',200.0,250.0,210.0, 'dnů','Počet dnů v roce, kdy je zapotřebí topit']
df.loc[len(df)] = ['waterPlusWasteUnitPrice',110.0,151.0,134.0, '1 m3','Cena vodného a stočného v CZK za m3']
df.loc[len(df)] = ['internetConnectivityPrice',350.0,1000,600.0, '1 měsíc','Náklady na internetové připojení']
df.loc[len(df)] = ['electricityEnergyPrice',6.5,9.0,8.64, 'CZK za 1 kWh','Náklady na 1 kWh získanou z elektřiny']
df.loc[len(df)] = ['woodEnergyPrice',0.95,1.3,1.0, 'CZK za 1 kWh','Náklady na 1 kWh získanou z dřeva']
df.loc[len(df)] = ['gasEnergyPrice',2.0,2.5,2.2, 'CZK za 1 kWh','Náklady na 1 kWh získanou z plynu']
df.loc[len(df)] = ['oilEnergyPrice',2.5,3.2,2.8, 'CZK za 1 kWh','Náklady na 1 kWh získanou z topného oleje']
df.loc[len(df)] = ['svjPrice',20.0,40.0,35.0, 'CZK za 1 m2 a za 1 měsíc','Platba pro SVJ, vztažená na 1m2 bytu']
df.loc[len(df)] = ['centraHeatingEnergyPrice',2.88,4.7,3.8, 'CZK za 1 kWh','Náklady na 1 kWh při napojení na ústřední vytápění']
df.loc[len(df)] = ['penbAenergyHouse', 15.0, 50.0, 45.0,  'kWh na 1 m2 a rok','Měrná spotřeba energie na 1 m2 a rok pro nemovitost s PENB kategorií A - mimořádně úsporná']
df.loc[len(df)] = ['penbBenergyHouse', 50.0, 97.0, 90.0, 'kWh na 1 m2 a rok','Měrná spotřeba energie na 1 m2 a rok pro nemovitost s PENB kategorií B - velmi úsporná']
df.loc[len(df)] = ['penbCenergyHouse', 90.0,142.0,130.0, 'kWh na 1 m2 a rok','Měrná spotřeba energie na 1 m2 a rok pro nemovitost s PENB kategorií C - úsporná']
df.loc[len(df)] = ['penbDenergyHouse',130.0,191.0,180.0, 'kWh na 1 m2 a rok','Měrná spotřeba energie na 1 m2 a rok pro nemovitost s PENB kategorií D - méně úsporná']
df.loc[len(df)] = ['penbEenergyHouse',180.0,246.0,240.0, 'kWh na 1 m2 a rok','Měrná spotřeba energie na 1 m2 a rok pro nemovitost s PENB kategorií E - nehospodárná']
df.loc[len(df)] = ['penbFenergyHouse',240.0,286.0,280.0, 'kWh na 1 m2 a rok','Měrná spotřeba energie na 1 m2 a rok pro nemovitost s PENB kategorií F - velmi nehospodárná']
df.loc[len(df)] = ['penbGenergyHouse',286.0,400.0,300.0, 'kWh na 1 m2 a rok','Měrná spotřeba energie na 1 m2 a rok pro nemovitost s PENB kategorií G - mimořádně nehospodárná']
df.loc[len(df)] = ['penbAenergyFlat', 20.0, 40.0, 30.0,  'kWh na 1 m2 a rok','Měrná spotřeba energie na 1 m2 a rok pro byt v nemovitosti s PENB kategorií A - mimořádně úsporná']
df.loc[len(df)] = ['penbBenergyFlat', 35.0, 60.0, 50.0, 'kWh na 1 m2 a rok','Měrná spotřeba energie na 1 m2 a rok pro byt v nemovitosti s PENB kategorií B - velmi úsporná']
df.loc[len(df)] = ['penbCenergyFlat', 45.0,80.0,70.0, 'kWh na 1 m2 a rok','Měrná spotřeba energie na 1 m2 a rok pro byt v nemovitosti s PENB kategorií C - úsporná']
df.loc[len(df)] = ['penbDenergyFlat',70.0,110.0,90.0, 'kWh na 1 m2 a rok','Měrná spotřeba energie na 1 m2 a rok pro byt v nemovitosti s PENB kategorií D - méně úsporná']
df.loc[len(df)] = ['penbEenergyFlat',100.0,150.0,120.0, 'kWh na 1 m2 a rok','Měrná spotřeba energie na 1 m2 a rok pro byt v nemovitosti s PENB kategorií E - nehospodárná']
df.loc[len(df)] = ['penbFenergyFlat',140.0,190.0,170.0, 'kWh na 1 m2 a rok','Měrná spotřeba energie na 1 m2 a rok pro byt v nemovitosti s PENB kategorií F - velmi nehospodárná']
df.loc[len(df)] = ['penbGenergyFlat',180.0,400.0,220.0, 'kWh na 1 m2 a rok','Měrná spotřeba energie na 1 m2 a rok pro byt v nemovitosti s PENB kategorií G - mimořádně nehospodárná']
df.loc[len(df)] = ['efficiencyKondKotel',0.9,0.98,0.95, '','Koeficient účinnosti pro moderní kondenzační plynový kotel']
df.loc[len(df)] = ['efficiencyPrimotop',1.0,1.0,1.0, '','Koeficient účinnosti pro elektrický přímotop']
df.loc[len(df)] = ['efficiencyPodlahoveVytapeni',1.0,1.0,1.0, '','Koeficient účinnosti pro podlahové vytápění']
df.loc[len(df)] = ['efficiencyCentralHeating',0.8,0.95,0.9, '','Koeficient účinnosti pro dálkové/centrální vytápění']
df.loc[len(df)] = ['heatingFactorTCvzduchVoda',2.4,4.0,3.0, '','Topný faktor pro tepelné čerpadlo vzduch-voda']
df.loc[len(df)] = ['heatingFactorTCzemeVoda',3.5,5.0,4.2, '','Topný faktor pro tepelné čerpadlo země-voda']
df.loc[len(df)] = ['propertyMaintenanceCoef',0.1,5,1, 'koeficient','Procent z ceny nemovitosti,které je počítáno ročně na údržbu']
df.loc[len(df)] = ['warmMealNumber',0,3,1, 'počet','Počet teplých jídel denně, vařených doma']
df.loc[len(df)] = ['warmMealEnergy',0.5,1.3,0.8, 'kWh','Energie nezbytná pro přípravu jednoho jídla']
df = df.set_index('key')

### Reads row of the frame, identified by the given key
def getParameter(key) -> [float, float,float,str, str]:
    minValue = df.loc[df.index == key, 'minValue']
    minValue = minValue.iloc[0] if not minValue.empty else None
    maxValue = df.loc[df.index == key, 'maxValue']
    maxValue = maxValue.iloc[0] if not maxValue.empty else None
    usedValue = df.loc[df.index == key, 'usedValue']
    usedValue = usedValue.iloc[0] if not usedValue.empty else None
    unit = df.loc[df.index == key, 'unit']
    unit = unit.iloc[0] if not unit.empty else None
    description = df.loc[df.index == key, 'description']
    description = description.iloc[0] if not description.empty else None
    return minValue, maxValue, usedValue, unit, description

##################################################################################
### Common methods for annual costs estimation
##################################################################################
### Heating calculation
def heatingCalculation (valueEnergy:float, heatingDays:float, valueEfficiency:float, price:float, heatingType:td.HeatingType,area:int, floors:int)->[float,float, int]:
    ratio = heatingDays / daysOfTheYear
    totalArea = area * floors
    if (heatingType == heatingType.TEPELNE_CERPADLO_VZDUCH_VODA or heatingType == heatingType.TEPELNE_CERPADLO_ZEME_VODA):
        totalEnergy = ((valueEnergy * totalArea) / valueEfficiency) * ratio
    else:
        totalEnergy = valueEnergy * totalArea * ratio * valueEfficiency
    heatingCosts = totalEnergy * price
    return (totalEnergy, heatingCosts, totalArea)

### Heating energy for the house
def heatingEnergy (categoryPENB:td.PENBcategory, area:int, floors:int, propertyType:td.PropertyType, heatingMedium:td.HeatingEnergy, heatingType:td.HeatingType)->[float, str]:
    penbDescription = mappingPENG.get(categoryPENB, "0")
    key = 'penb' + categoryPENB + 'energy'
    if(propertyType == td.PropertyType.BYT):
        key += 'Flat'
    else:
        key += 'House'
    minValueEnergy, maxValueEnergy, usedValueEnergy, unitEnergy, descriptionEnergy = getParameter(key)
    minValueHeatingDays, maxValueHeatingDays, usedValueHeatingDays, unitHeatingDays, descriptionHeatingDays = getParameter('heatingDaysOfTheYear')
    minValueEfficiency, maxValueEfficiency, usedValueEfficiency, unitEfficiency, descriptionEfficiency = heatingMediumEffciency(heatingType)
    minValuePrice, maxValuePrice, usedValuePrice, unitPrice, descriptionPrice = energyUnitPrice(heatingMedium)
    minEnergy,minCosts, totalArea = heatingCalculation(minValueEnergy, minValueHeatingDays, usedValueEfficiency, minValuePrice, heatingType,area, floors)
    maxEnergy, maxCosts, totalArea = heatingCalculation(maxValueEnergy, maxValueHeatingDays, usedValueEfficiency, maxValuePrice,heatingType, area, floors)
    optEnergy, optCosts, totalArea = heatingCalculation(usedValueEnergy, usedValueHeatingDays, usedValueEfficiency, usedValuePrice, heatingType, area, floors)
    print("                Vytápění")
    print("                --------")
    print("                Odhad roční spotřeby: ", format(optEnergy,",.2f")," kWh. Počítáme,že spotřeba se může pohybovat na intervalu:",format(minEnergy,",.2f"),"-",format(maxEnergy,",.2f"),"kWh ročně.")
    print("                Odhad roční platby  : ", format(optCosts,",.2f"), " CZK. Počítáme,že roční platba se může pohybovat na intervalu:",format(minCosts,",.2f"),"-",format(maxCosts,",.2f"),"CZK ročně.")
    if (propertyType == td.PropertyType.BYT):
        print("                     Předpoklady:")
        print("                         Pro účely tohoto odhadu předpokládáme, že náklady na vytápění nebudou součástí plateb pro SVJ atp.")
    print("                     Vysvětlení:")
    print("                         Je zadána nemovitost typu ",propertyType.name," v energetické kategorii", categoryPENB, ",což je nemovitost ", penbDescription,".")
    print("                         Pro tuto kategorii počítáme s nutnou energií na vytápění ve výši ",usedValueEnergy, unitEnergy)
    print("                         Jednotkovou cenu energie odhadujeme na", usedValuePrice, unitPrice, ".")
    print("                         Plocha nemovitosti je ",area," m2 * ",floors,"podlaží = ",totalArea," m2. Počítáme, že se bude topit ", int(usedValueHeatingDays), "dnů v roce.")
    print("                         Bude se topit mediem ", heatingMedium.name, " s užitím typu vytápění: ", heatingType.name,".")
    if (heatingType == heatingType.TEPELNE_CERPADLO_VZDUCH_VODA or heatingType == heatingType.TEPELNE_CERPADLO_VZDUCH_VODA):
        print("                         Pro daný typ tepelného čerpadla kalkulujeme s topným faktorem :",usedValueEfficiency,".")
    else:
        print("                         Pro daný typ vytápění kalkulujeme s topnou účinností :",usedValueEfficiency, ".")
    return (optCosts,"Vytápění")

### Energy price calculation. All energy in kWh, all prices in CZK
def energyUnitPrice (heatingMedium:td.HeatingEnergy) -> [float, float,float,str, str]:
    match (heatingMedium):
        case heatingMedium.ELEKTRINA :
            minValueEnergy, maxValueEnergy, usedValueEnergy, unitEnergy, descriptionEnergy = getParameter('electricityEnergyPrice')
        case heatingMedium.PLYN :
            minValueEnergy, maxValueEnergy, usedValueEnergy, unitEnergy, descriptionEnergy = getParameter('gasEnergyPrice')
        case heatingMedium.DREVO :
            minValueEnergy, maxValueEnergy, usedValueEnergy, unitEnergy, descriptionEnergy = getParameter('woodEnergyPrice')
        case heatingMedium.OLEJ :
            minValueEnergy, maxValueEnergy, usedValueEnergy, unitEnergy, descriptionEnergy = getParameter('oilEnergyPrice')
        case heatingMedium.UTO :
            minValueEnergy, maxValueEnergy, usedValueEnergy, unitEnergy, descriptionEnergy = getParameter('centraHeatingEnergyPrice')
    return (minValueEnergy, maxValueEnergy, usedValueEnergy, unitEnergy, descriptionEnergy)

### Reads heating efficiency factors for heating methods
def heatingMediumEffciency (heatingType:td.HeatingType)  -> [float, float,float,str, str]:
    match (heatingType):
        case heatingType.KONDENZACNI_KOTEL_PLYN :
            minValueEfficiency, maxValueEfficiency, usedValueEfficiency, unitEfficiency, descriptionEfficiency = getParameter('efficiencyKondKotel')
        case heatingType.PRIMOTOP :
            minValueEfficiency, maxValueEfficiency, usedValueEfficiency, unitEfficiency, descriptionEfficiency = getParameter('efficiencyPrimotop')
        case heatingType.PODLAHOVE_VYTAPENI :
            minValueEfficiency, maxValueEfficiency, usedValueEfficiency, unitEfficiency, descriptionEfficiency = getParameter('efficiencyPodlahoveVytapeni')
        case heatingType.TEPELNE_CERPADLO_VZDUCH_VODA :
            minValueEfficiency, maxValueEfficiency, usedValueEfficiency, unitEfficiency, descriptionEfficiency = getParameter('heatingFactorTCvzduchVoda')
        case heatingType.TEPELNE_CERPADLO_ZEME_VODA :
            minValueEfficiency, maxValueEfficiency, usedValueEfficiency, unitEfficiency, descriptionEfficiency = getParameter('heatingFactorTCzemeVoda')
        case heatingType.CENTRALNI_VYTAPENI:
            minValueEfficiency, maxValueEfficiency, usedValueEfficiency, unitEfficiency, descriptionEfficiency = getParameter('efficiencyCentralHeating')
    return (minValueEfficiency, maxValueEfficiency, usedValueEfficiency, unitEfficiency, descriptionEfficiency)

### Price function for SVJ fees estimation
def svjPrice(area, inhabitants):
    if(inhabitants > 800000):
        coef = 1.0
    elif(inhabitants > 500000 and inhabitants <= 800000):
        coef = 0.8
    elif(inhabitants > 200000 and inhabitants <= 500000):
        coef = 0.6
    elif (inhabitants <= 200000):
        coef = 0.5
    else:
        coef = 0
    if(area <= 50):
        price = 3000
    if (area > 50 and area <= 100):
        price = 5000
    if (area > 100 and area <= 150):
        price = 6500
    if (area > 150):
        price = 10000
    unitPrice = price * coef
    totalPrice = unitPrice * monthOfTheYear
    return (totalPrice, unitPrice)

### Hot water energy for the house
def hotWaterEnergy (persons:int, warmingEnergy:td.HeatingEnergy, propertyType:td.PropertyType )->[float, float,str]:
    minValueConsumption, maxValueConsumption, usedValueConsumption, unitConsumption, descriptionConsumption = getParameter('dailyHotWaterConsumption')
    minTempMin, maxTempMin, usedTempMin, unitTempMin, descriptionTempMin = getParameter('tempMin')
    minTempMax, maxTempMax, usedTempMax, unitTempMax, descriptionTempMax = getParameter('tempMax')
    minPriceEnergy, maxPriceEnergy, usedPriceEnergy, unitPrice, descriptionPrice = energyUnitPrice(warmingEnergy)
    if warmingEnergy == td.HeatingEnergy.ELEKTRINA:
        efficiency = 0.95
    elif warmingEnergy == td.HeatingEnergy.PLYN:
        efficiency = 0.8
    else:
        efficiency = 0.9
    minConsumption = persons * minValueConsumption * daysOfTheYear
    minEnergy = ((minTempMax - maxTempMin) * cwh * minConsumption * efficiency) / 1000
    minCosts = minEnergy * minPriceEnergy
    maxConsumption = persons * maxValueConsumption * daysOfTheYear
    maxEnergy = ((maxTempMax - minTempMin) * cwh * maxConsumption * efficiency) / 1000
    maxCosts = maxEnergy * maxPriceEnergy
    optConsumption = persons * usedValueConsumption * daysOfTheYear
    optEnergy = ((usedTempMax - usedTempMin) * cwh * optConsumption * efficiency) / 1000
    optCosts = optEnergy * usedPriceEnergy
    print("                Ohřev teplé vody")
    print("                ----------------")
    print("                Odhad roční spotřeby: ",format(optEnergy,",.2f")," kWh. Počítáme,že spotřeba se může pohybovat na intervalu:",format(minEnergy,",.2f"),"-",format(maxEnergy,",.2f"),"kWh ročně.")
    print("                Odhad roční platby  : ",format(optCosts,",.2f"), " CZK. Počítáme,že roční platba se může pohybovat na intervalu:",format(minCosts,",.2f"),"-",format(maxCosts,",.2f"),"CZK ročně.")
    if (propertyType == td.PropertyType.BYT):
        print("                     Předpoklady:")
        print("                         Pro účely tohoto odhadu předpokládáme, že náklady na ohřev teplé vody nebudou součástí plateb pro SVJ atp.")
    print("                     Vysvětlení:")
    print("                         Je zadáno,že bude zajišťována teplá voda každý den v roce pro tento počet osob: ",persons,".")
    print("                         Každá osoba denně spotřebuje ",format(usedValueConsumption,",.2f"), ", litru teplé vody což dělá ročně",format(optConsumption/1000,",.2f"),"m3 vody.")
    print("                         Voda bude ohřívána z",usedTempMin,"stupnu C na", usedTempMax,"stupnu C.Pro ohrev bude pouzito",warmingEnergy.name,"a bojleru s účinností ",efficiency,".")
    print("                         Jednotkovou cenu energie odhadujeme na", usedPriceEnergy, unitPrice, ".")
    return (optConsumption, optCosts,"Teplá voda")

### Costs of hot cooking meals
def hotCookingEnergy (persons:int,warmingEnergy:td.HeatingEnergy, propertyType:td.PropertyType )->[float,str]:
    minMealNumber, maxMealNumber, usedMealNumber, unitMeal, descriptionMeal = getParameter('warmMealNumber')
    minMealEnergy, maxMealEnergy, usedMealEnergy, unitEnergy, descriptionEnergy = getParameter('warmMealEnergy')
    if(warmingEnergy == td.HeatingEnergy.ELEKTRINA):
        minPriceEnergy, maxPriceEnergy, usedPriceEnergy, unitPrice, descriptionPrice = energyUnitPrice(warmingEnergy)
    else:
        minPriceEnergy, maxPriceEnergy, usedPriceEnergy, unitPrice, descriptionPrice = energyUnitPrice(td.HeatingEnergy.PLYN)
    minEnergy = minMealNumber * minMealEnergy * persons * daysOfTheYear * 0.75
    minCosts = minEnergy * minPriceEnergy
    maxEnergy = maxMealNumber * maxMealEnergy * persons * daysOfTheYear * 0.75
    maxCosts = maxEnergy * maxPriceEnergy
    optEnergy = usedMealNumber * usedMealEnergy * persons * daysOfTheYear * 0.75
    optCosts = optEnergy * usedPriceEnergy
    print("                Ohřev teplého jídla")
    print("                -------------------")
    print("                Odhad roční spotřeby: ", format(optEnergy, ",.2f"), " kWh. Spotřeba se může pohybovat na intervalu:", format(minEnergy, ",.2f"), "-",format(maxEnergy, ",.2f"), "kWh ročně.")
    print("                Odhad roční platby  : ", format(optCosts, ",.2f")," CZK. Počítáme,že roční platba se může pohybovat na intervalu:", format(minCosts, ",.2f"), "-", format(maxCosts, ",.2f"), "CZK ročně.")
    if (propertyType == td.PropertyType.BYT):
        print("                     Předpoklady:")
        print("                         Pro účely tohoto odhadu předpokládáme, že náklady na ohřev teplé vody nebudou součástí plateb pro SVJ atp.")
    print("                     Vysvětlení:")
    print("                         Jednotková cena energie je odhadnuta na", usedPriceEnergy, unitPrice, ".")
    print("                         Počítáme,že teplá jídla budou vařena", int(daysOfTheYear * 0.75), "dnů v roce (tj. cca.3/4 roku) pro tento počet osob: ", persons, ".")
    print("                         Denně se bude vařit ",int(usedMealNumber),"x.", "Kalkulace energetické spotřeby na 1 porci je ",usedMealEnergy, unitEnergy,".")
    return(optCosts, "Vaření")

### Costs of the fresh water
def freshWaterConsumption (persons:int, hotCons:float)->[float,str]:
    minCons, maxCons, usedCons, unitCons, descriptionCons = getParameter('dailyNormalWaterConsumption')
    minPrice, maxPrice, usedPrice, unitPrice, descriptionPrice = getParameter('waterPlusWasteUnitPrice')
    minCons *= persons
    maxCons *= persons
    usedCons *= persons
    minCons += hotCons
    maxCons += hotCons
    usedCons += hotCons
    minCons *= 0.001
    maxCons *= 0.001
    usedCons *= 0.001
    minCosts = minCons * minPrice
    maxCosts = maxCons * maxPrice
    optCosts = usedCons * usedPrice
    print("                Vodné a stočné")
    print("                --------------")
    print("                Odhad roční spotřeby: ", format(usedCons, ",.2f"), " m3. Spotřeba se může pohybovat na intervalu:", format(minCons, ",.2f"), "-",format(maxCons, ",.2f"), "m3 ročně.")
    print("                Odhad roční platby  : ", format(optCosts, ",.2f")," CZK. Počítáme,že roční platba se může pohybovat na intervalu:", format(minCosts, ",.2f"), "-", format(maxCosts, ",.2f"), "CZK ročně.")
    print("                     Předpoklady:")
    print("                         1. Pro účely tohoto odhadu předpokládáme, že náklady na ohřev teplé vody nebudou součástí plateb pro SVJ atp.")
    print("                         2. Předpokládáme,že nemovitost NENÍ vybavena čístírnou odpadních vod a že likvidace použité vody je zpoplatněna ve stočném.")
    print("                     Vysvětlení:")
    print("                         Počet osob u kterých předpokládáme,že budou vodu spotřebovávat je ",persons,".")
    print("                         Předpokládáme,že jedna osoba denně spotřebuje ",format(usedCons,",.2f"), "l vody (jak teplé, tak studené).")
    print("                         Jednotková cena vodného a stočného je odhadnuta na", usedPrice, "CZK za", unitPrice, ".")
    return(optCosts,"Vodné a stočné")

### Realty oldness coeficient for the maintenance estimation
def realtyOldnessCoeficient (ageProperty) -> [float]:
    local = time.localtime()
    year = int (local[0]) - int(ageProperty)
    if( year >= 2015 ):
        coef = 0.8
    elif(year < 2015 and year >= 1990):
        coef = 1.0
    elif(year < 1990 and year >= 1970):
        coef = 1.5
    else:
        coef = 2.5
    return (coef)

### Realty complexity coeficient for the Maintenance cost estimation in CZK
def realtyComplexityCoeficient (floors) -> float:
    if(floors == 1):
        coef = 1.0
    elif(floors==2):
        coef = 1.2
    elif(floors==3):
        coef = 1.5
    else:
        coef = 2.0
    return (coef)

### Maintenance cost estimation
def realtyMaintenanceCost (ageProperty:int, priceProperty:float, floors:int, propertyType:td.PropertyType ) ->[float,str]:
    oldnessCoef  = realtyOldnessCoeficient(ageProperty)
    complexityCoef = realtyComplexityCoeficient(floors)
    if(propertyType == td.PropertyType.BYT):
        typeCoef = 0.005
    elif(propertyType == td.PropertyType.DUM):
        typeCoef = 0.01
    else:
        typeCoef = 0.01
    priceMaintenance = priceProperty * oldnessCoef * complexityCoef * typeCoef
    print("                Údržba nemovitosti")
    print("                ------------------")
    print("                Odhad roční platby  : ", format(priceMaintenance, ",.2f")," CZK.")
    print("                     Předpoklady:")
    print("                         1. Do orientačního odhadu nezahrnujeme náklady na údržbu okolí nemovitosti, doplňkových staveb a vybavení.")
    print("                     Vysvětlení:")
    print("                         Cenu nemovitosti typu",propertyType.name,"odhadujeme na základě: ")
    print("                         1. Její tržní ceny",format(priceProperty,",.2f"),"CZK.")
    print("                         2. Přihlédnutím k typu nemovitosti: ", propertyType.name,", z čehož byl stanoven pro typ stavby:", format(typeCoef, ",.2f"))
    print("                         3. Komplexity stavby hrubě určené z počtu pater: ", int(floors),", z čehož byl stanoven koeficient komplexity:", format(complexityCoef,",.2f"))
    print("                         4. Vyhodnocení stáří nemovitosti od data koladudace: ", int(ageProperty),"let, z čehož byl stanoven koeficient:", format(oldnessCoef, ",.2f"))
    return (priceMaintenance,"Údržba nemovitosti")

### Population coefficient taxcalculation
def realtyTaxCoeficient (city:str, inhabitants:int) -> [float, int]:
    exception = 0
    if(inhabitants <= 1000):
        coef = 1.0
    elif(inhabitants > 1000 and inhabitants <= 6000):
        coef = 1.4
    elif (inhabitants > 6000 and inhabitants <= 10000):
        coef = 1.6
    elif (inhabitants > 10000 and inhabitants <= 25000):
        coef = 2.0
    elif (inhabitants > 25000 and inhabitants <= 50000):
        coef = 2.5
    elif (inhabitants > 50000):
        coef = 3.5
    if(city == 'Praha'):
        coef = 4.5
        exception = 1
    if (city in taxCityExceptions):
        coef = 3.5
        exception = 1
    return (coef, exception)

### Realty tax calculation,Returns tax in CZK
def realtyTax (city:str, inhabitants:int, areaBuild:int , propertyType:td.PropertyType, floors:int, areaLand:int) -> [float, str, float, str, float, str]:
    taxFamilyHouse = 0
    taxLand = 0
    taxFlat = 0
    coeficientPopulation, exception = realtyTaxCoeficient(city, inhabitants)
    if(propertyType == td.PropertyType.DUM):
        floorCoeficient = 1 + (0.1 * (floors-1))
        taxFamilyHouse = houseAreaUnitPrice * areaBuild * coeficientPopulation * coeficientLocal * floorCoeficient
        taxLand = landAreaUnitPrice * areaLand * coeficientPopulation * coeficientLocal
    elif(propertyType == td.PropertyType.BYT):
        taxFlat = flatAreaUnitPrice * areaBuild * coeficientPopulation * coeficientLocal

    print("                Daň z nemovitosti")
    print("                -----------------")
    print("                Odhad roční platby  : ")
    if(propertyType == td.PropertyType.DUM):
        print("                                      Daň z domu   : ", format(taxFamilyHouse, ",.2f"), " CZK.")
        print("                                      Daň z pozemku: ",format(taxLand, ",.2f"), " CZK.")
    elif(propertyType == td.PropertyType.BYT):
        print("                                      Daň z bytu   : ", format(taxFlat, ",.2f"), " CZK.")
    else:
        print("")
    if (propertyType == td.PropertyType.DUM or propertyType == td.PropertyType.BYT ):
        print("                     Vysvětlení:")
        print("                         Vzhledem k tomu, že se jedná o daň, neposkytujeme k odhadu daně interval hodnot.")
        print("                         Při výpočtu vycházíme z platného znění zákona č. 338/1992 Sb. Odhad daně provádíme pouze pro typy nemovitosti DUM resp.DUM s POZEMKEM a BYT.")
        print("                         Do výpočtu vstupuje:")
        if(propertyType == td.PropertyType.DUM):
            print("                              1. Zastavěná plocha domu: ", areaBuild, "m2 a plocha pozemku: ", areaLand, "m2. Legislativa zde předpokládá sazbu ",houseAreaUnitPrice,"CZK/m2")
        else:
            print("                              1. Plocha bytu          : ", areaBuild, "m2. Legislativa zde předpokládá sazbu ",houseAreaUnitPrice,"CZK/m2")
        print("                                 Uvádíte,že stavba má ", floors,"patra, což vede k navýšení koeficientu,pokud má stavba více než 1 nadzemní podlaží.")
        print("                              2. Pokud je typ nemovitosti uveden jako ",td.PropertyType.DUM.name,"potom ho pro odhad daně počítáme jako RODINNÝ DŮM. Podle toho nastavujeme Koeficient typu nemovitosti.")
        print("                                 Pozemek kolem domu pro jednoduchost daňově klasifikujeme jako ZASTAVĚNÁ PLOCHA A NÁDVOŘÍ. Podle toho nastavujeme Koeficient typu pozemku.")
        print("                                 Pro pozemek daného typu s výměrou ",areaLand,"m2 je nastavena sazba ", landAreaUnitPrice,"CZK/m2")
        print("                              3. Nemovitost se nachází v obci",city," která má přibližně ",inhabitants,"obyvatel. Proto nastavujeme koeficient velikosti obce na ",coeficientPopulation)
        if(exception == 1):
            print("                                Koeficient je zde navýšen, protože obec patří mezi města s navýšeným koeficientem dle zákona.")
        print("                              4. Nastavení místního koeficientu (který si určuje sama obec) se nám pro obec ",city,"nepodařilo dohledat.")
    return (taxFamilyHouse, "Daň z nemovitosti - dům", taxLand, "Daň z nemovitosti - pozemek", taxFlat, "Daň z nemovitosti - byt")

### SVJ Costs
def svjPrice(areaFlat:int) -> [float, str]:
    minSvjPrice, maxSvjPrice, usedSvjPrice, unitSvjPrice, descriptionSvjPrice = getParameter('svjPrice')
    minSvjCosts = minSvjPrice * areaFlat * monthOfTheYear
    maxSvjCosts = maxSvjPrice * areaFlat * monthOfTheYear
    optSvjCosts = usedSvjPrice * areaFlat * monthOfTheYear
    print("                Platby SVJ")
    print("                ----------")
    print("                Odhad roční platby  : ", format(optSvjCosts, ",.2f")," CZK. Počítáme,že roční platba se může pohybovat na intervalu:", format(minSvjCosts, ",.2f"), "-",format(maxSvjCosts, ",.2f"), "CZK ročně.")
    print("                     Vysvětlení:")
    print("                         Tato položka zahrnuje platby pro společenství vlastníků bytových jednotek,které v tomto případě kryjí:")
    print("                            1. Příspěvek do fondu oprav,")
    print("                            2. Správu domu,")
    print("                            3. Pojištění domu,")
    print("                            4. Úklid,")
    print("                            5. Provoz společných prostor.")
    print("                         Pro výpočet jsme použili odhad ",usedSvjPrice, unitSvjPrice,".")
    return (optSvjCosts, "Platby SVJ")

### Internet connectivity costs calculation
def internetPrice () -> [float, str]:
    minPrice, maxPrice, usedPrice, unitPrice, description = getParameter('internetConnectivityPrice')
    minCosts = minPrice * monthOfTheYear
    maxCosts = maxPrice * monthOfTheYear
    optCosts = usedPrice * monthOfTheYear
    print("                Internetové připojení")
    print("                ---------------------")
    print("                Odhad roční platby  : ", format(optCosts, ",.2f")," CZK. Počítáme,že roční platba se může pohybovat na intervalu:", format(minCosts, ",.2f"), "-",format(maxCosts, ",.2f"), "CZK ročně.")
    return (optCosts,"Internetové připojení")










