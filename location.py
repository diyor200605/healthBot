import requests

API_KEY = "eae31fe2-5a90-4a25-bb2d-4c37f73ac232"


def get_city_coordinates(city_name):
    url = "https://catalog.api.2gis.com/3.0/items/geocode"

    params = {
        "q": city_name,
        "fields": "items.point",
        "key": API_KEY,
        "locale": "uz_UZ",
    }

    try:
        response = requests.get(url, params=params)
        if response.status_code == 200:
            data = response.json()
            items = data.get("result", {}).get("items", [])

            if items:
                point = items[0].get("point", {})
                lat = point.get("lat")
                lon = point.get("lon")

                if lat and lon:
                    return lat, lon

        return None

    except Exception as e:
        print(e)
        return None


def search_places(query, latitude, longitude, radius=5000):
    url = "https://catalog.api.2gis.com/3.0/items"

    params = {
        "q": query,
        "point": f"{longitude},{latitude}",
        "radius": radius,
        "type": "branch",
        "key": API_KEY,
        "locale": "uz_UZ",
        "page_size": 10,
        "fields": "items.point,items.address,items.contact_groups,items.schedule,items.rubrics",
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            items = data.get("result", {}).get("items", [])

            places = []
            for item in items:
                phones = []
                contact_groups = item.get("contact_groups", [])
                for group in contact_groups:
                    for contact in group.get("contacts", []):
                        if contact.get("type") == "phone":
                            phones.append(contact.get("text", ""))

                schedule = item.get("schedule", {})
                is_open = schedule.get("is_open_now")
                working_hours = ""
                if is_open is not None:
                    working_hours = "Open Now" if is_open else "Closed"

                place_data = {
                    "name": item.get("name", "No name"),
                    "address": item.get("address_name", "No address"),
                    "phones": phones,
                    "working_hours": working_hours,
                    "rubrics": [r.get("name", "") for r in item.get("rubrics", [])],
                    "latitude": item.get("point", {}).get("lat"),
                    "longitude": item.get("point", {}).get("lon"),
                }

                places.append(place_data)
            return places
        else:
            print("API error:", response.status_code)
            return []

    except Exception as e:
        print("API error:", e)
        return []


def format_places(places):
    if not places:
        return "Ничего не найдено"

    result = [f"Найдено: {len(places)} результатов\n" + "=" * 40]

    for i, place in enumerate(places, 1):
        place_info = [f"{i}. {place['name']}", f"Адрес: {place['address']}"]

        if place["working_hours"]:
            place_info.append(f"Статус: {place['working_hours']}")

        if place["phones"]:
            phones_str = ", ".join(place["phones"])
            place_info.append(f"Телефоны: {phones_str}")

        result.append("\n".join(place_info))
        result.append("=" * 40)

    return "\n".join(result)


def format_single_place(place, current_idx, total_count):
    place_info = [
        f"📍 {place['name']}\n",
        f"📫 Адрес: {place['address']}",
    ]
    if place["working_hours"]:
        status_emoji = "🟢" if "Open" in place["working_hours"] else "🔴"
        place_info.append(f"{status_emoji} {place['working_hours']}")

    if place["phones"]:
        phone_str = ",".join(place["phones"])
        place_info.append(f"📞 Телефоны: {phone_str}")

    if place["rubrics"]:
        rubrics_str = ",".join(place["rubrics"][:4])
        place_info.append(f"🏥 Категории: {rubrics_str}")

    place_info.append(f"\n━━━━━━━━━━━━━━━━━━━━\n📊 {current_idx + 1}/{total_count}")

    return "\n".join(place_info)
