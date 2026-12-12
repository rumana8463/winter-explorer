
import pandas as pd


def generate_packing_list(activity):

    activity_type = activity["activity"]
    feels_like = activity["window_feels_like"]
    gusts = activity["window_gust"]
    precipitation = activity["window_precipitation"]
    snow_depth = activity["window_snow_depth"]

    clothing = [
        "Moisture-wicking base layers",
        "Warm insulating midlayer",
        "Windproof outer shell",
        "Warm hat",
        "Gloves",
        "Wool or synthetic socks"
    ]

    equipment = [
        "Water bottle",
        "Energy snacks",
        "Charged mobile phone",
        "Small first aid kit",
        "Headlamp",
        "Sunscreen and lip balm"
    ]

    # Temperature-based recommendations
    if feels_like < 32:
        clothing.extend([
            "Thermal base layers",
            "Insulated gloves",
            "Insulated winter footwear",
            "Neck gaiter"
        ])

        equipment.append("Insulated water bottle")

    if feels_like < 20:
        clothing.extend([
            "Extra insulating layer",
            "Insulated pants",
            "Spare gloves"
        ])

        equipment.append("Hand warmers")

    if feels_like < 10:
        clothing.extend([
            "Heavy insulated jacket",
            "Face protection",
            "Insulated mittens"
        ])

    # Wind-based recommendations
    if gusts >= 20:
        clothing.extend([
            "Windproof pants",
            "Face protection"
        ])

    # Precipitation-based recommendations
    if precipitation >= 40:
        clothing.extend([
            "Waterproof jacket",
            "Waterproof pants"
        ])

        equipment.append("Waterproof backpack cover")

    # Snow conditions
    if pd.notna(snow_depth) and snow_depth >= 2:
        clothing.append("Waterproof gaiters")

    # Activity-specific equipment
    if activity_type == "Hiking":
        equipment.extend([
            "Winter hiking boots",
            "Trekking poles",
            "Offline trail map",
            "Traction devices if trails are icy"
        ])

    elif activity_type == "Walking":
        equipment.extend([
            "Winter walking shoes or boots",
            "Traction devices if paths are icy"
        ])

    elif activity_type == "Snowshoeing":
        equipment.extend([
            "Snowshoes",
            "Trekking poles with snow baskets",
            "Waterproof winter boots",
            "Offline trail map"
        ])

    elif activity_type == "Cross-country skiing":
        equipment.extend([
            "Cross-country skis",
            "Cross-country ski boots",
            "Ski poles",
            "Trail map"
        ])

        clothing.append("Breathable active insulation")

    elif activity_type == "Downhill skiing":
        equipment.extend([
            "Downhill skis and bindings",
            "Ski boots",
            "Ski poles",
            "Ski helmet",
            "Ski goggles",
            "Lift ticket or reservation if required"
        ])

        clothing.extend([
            "Waterproof ski jacket",
            "Waterproof ski pants"
        ])

    elif activity_type == "Photography":
        equipment.extend([
            "Camera",
            "Spare batteries",
            "Lens cloth",
            "Weather-resistant camera bag"
        ])

        clothing.append("Photography-friendly gloves")

    elif activity_type == "Ice skating":
        equipment.extend([
            "Ice skates",
            "Helmet",
            "Skate guards"
        ])

    elif activity_type == "Sledding":
        equipment.extend([
            "Sled",
            "Helmet"
        ])

        clothing.extend([
            "Waterproof snow pants",
            "Waterproof gloves",
            "Waterproof winter boots"
        ])

    elif activity_type == "Snow tubing":
        equipment.extend([
            "Helmet",
            "Tubing reservation or ticket"
        ])

        clothing.extend([
            "Waterproof snow pants",
            "Waterproof gloves",
            "Waterproof winter boots"
        ])

    if activity["duration_hours"] >= 3:
        equipment.extend([
            "Extra food and water",
            "Portable power bank"
        ])

    # Remove duplicates while preserving order
    clothing = list(dict.fromkeys(clothing))
    equipment = list(dict.fromkeys(equipment))

    return {
        "clothing": clothing,
        "equipment": equipment
    }
