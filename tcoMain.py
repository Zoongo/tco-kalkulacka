##################################################################################
### TCO - proof of the concept
##################################################################################

import annualCosts as ac
import tcoDatatypes as td

### Test parameters setup
categoryPENB  = td.PENBcategory.B
propertyType = td.PropertyType.DUM
heatingEnergy = td.HeatingEnergy.ELEKTRINA
warmingEnergy = td.HeatingEnergy.ELEKTRINA
cookingEnergy = td.HeatingEnergy.ELEKTRINA
heatingType = td.HeatingType.TEPELNE_CERPADLO_VZDUCH_VODA
areaHouse = 150
areaLand = 800
floors = 2
peopleNumber = 4
propertyPrice = 12000000
propertyOldness = 11
population = 2400
city = "Vřesina"

print("Test parameters setup...")
print("Kategorie PENB        :", categoryPENB.name)
print("Typ nemovitosti       :", propertyType.name)
print("Typ energie vytápění  :", heatingEnergy.name)
print("Typ energie ohřev vody:", warmingEnergy.name)
print("Typ energie vaření    :", cookingEnergy.name)
print("Typ vytápění          :", heatingType.name)
print("Plocha domu/bytu      :", areaHouse)
print("Plocha pozemku        :", areaLand)
print("Počet podlaží         :", floors)
print("Počet bydlících       :", peopleNumber)
print("Cena nemovitosti      :", propertyPrice)
print("Stáří nemovitosti     :", propertyOldness)
print("Počet obyvatel obce   :", population)
print("Název obce            :", city)


### Annual costs
def annualCosts(categoryPENB:td.PENBcategory,propertyType:td.PropertyType, heatingEnergy:td.HeatingEnergy, warmingEnergy:td.HeatingEnergy, cookingEnergy:td.HeatingEnergy,heatingType:td.HeatingType, areaHouseFlat:int, areaLand:int, floors:int, peopleNumber:int,propertyPrice:float,propertyOldness:int, population:float, city:str):
    ###print("=============================================================")
    ###print("ODHAD ROČNÍCH NÁKLADŮ, SPOJENÝCH S NEMOVITOSTÍ PRO ÚČEL NÁKUP")
    ###print("=============================================================")
    print("")
    if(heatingEnergy != td.HeatingEnergy.NONE):
        ac.heatingEnergy(categoryPENB.name, areaHouseFlat, floors,  propertyType, heatingEnergy, heatingType)
        print("")
    if(warmingEnergy != td.HeatingEnergy.NONE):
        hotConsumption, hotCosts, desc = ac.hotWaterEnergy(peopleNumber, warmingEnergy, propertyType)
        print("")
    if (cookingEnergy != td.HeatingEnergy.NONE):
        ac.hotCookingEnergy (peopleNumber,cookingEnergy, propertyType)
        print("")
    ac.freshWaterConsumption (peopleNumber, hotConsumption)
    print("")
    ac.realtyMaintenanceCost (propertyOldness, propertyPrice, floors, propertyType)
    print("")
    ac.realtyTax (city, population, areaHouseFlat   , propertyType, floors, areaLand)
    print("")
    if (propertyType == td.PropertyType.BYT):
        ac.svjPrice(areaHouseFlat)
    print("")
    ac.internetPrice()
    return

if __name__ == "__main__":
    ### Test parameters setup
    categoryPENB  = td.PENBcategory.B
    propertyType = td.PropertyType.DUM
    heatingEnergy = td.HeatingEnergy.ELEKTRINA
    warmingEnergy = td.HeatingEnergy.ELEKTRINA
    cookingEnergy = td.HeatingEnergy.ELEKTRINA
    heatingType = td.HeatingType.TEPELNE_CERPADLO_VZDUCH_VODA
    areaHouse = 150
    areaLand = 800
    floors = 2
    peopleNumber = 4
    propertyPrice = 12000000
    propertyOldness = 11
    population = 2400
    city = "Vřesina"

    print("Test parameters setup...")
    print("Kategorie PENB        :", categoryPENB.name)
    print("Typ nemovitosti       :", propertyType.name)
    print("Typ energie vytápění  :", heatingEnergy.name)
    print("Typ energie ohřev vody:", warmingEnergy.name)
    print("Typ energie vaření    :", cookingEnergy.name)
    print("Typ vytápění          :", heatingType.name)
    print("Plocha domu/bytu      :", areaHouse)
    print("Plocha pozemku        :", areaLand)
    print("Počet podlaží         :", floors)
    print("Počet bydlících       :", peopleNumber)
    print("Cena nemovitosti      :", propertyPrice)
    print("Stáří nemovitosti     :", propertyOldness)
    print("Počet obyvatel obce   :", population)
    print("Název obce            :", city)

    annualCosts(td.PENBcategory.B, td.PropertyType.DUM, td.HeatingEnergy.ELEKTRINA, td.HeatingEnergy.ELEKTRINA, td.HeatingEnergy.ELEKTRINA, td.HeatingType.PRIMOTOP, 150, 800, 2, 4,11500000,11, 2400, "Vřesina")




