"""Catalog in the exact output order recorded in the team's legacy export."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Monument:
    label: str
    name: str
    location: str = ""
    history: str = ""


CLASSES = (
    Monument("Ajanta Caves", "Ajanta Caves", "Maharashtra", "Buddhist rock-cut caves known for their murals, sculptures and monastic halls."),
    Monument("Charar-E- Sharif", "Charar-e-Sharif", "Budgam, Jammu and Kashmir", "A shrine associated with Kashmiri Sufi saint Sheikh Noor-ud-din Noorani."),
    Monument("Chhota_Imambara", "Chhota Imambara", "Lucknow, Uttar Pradesh", "An Awadhi congregational hall and mausoleum commissioned by Muhammad Ali Shah."),
    Monument("Ellora Caves", "Ellora Caves", "Maharashtra", "A rock-cut complex containing Buddhist, Hindu and Jain monuments, including the Kailasa temple."),
    Monument("Fatehpur Sikri", "Fatehpur Sikri", "Uttar Pradesh", "A Mughal capital established by Akbar, known for its red sandstone palaces and civic buildings."),
    Monument("Gateway of India", "Gateway of India", "Mumbai, Maharashtra", "A harbour arch built to commemorate the visit of King George V and Queen Mary to India."),
    Monument("Humayun_s Tomb", "Humayun’s Tomb", "New Delhi", "A Mughal garden tomb commissioned by Humayun’s widow, Bega Begum."),
    Monument("India gate pics", "India Gate", "New Delhi", "A war memorial designed by Edwin Lutyens and dedicated to soldiers of the British Indian Army."),
    Monument("Khajuraho", "Khajuraho Temples", "Madhya Pradesh", "A group of Hindu and Jain temples built under the Chandela dynasty."),
    Monument("Sun Temple Konark", "Konark Sun Temple", "Konark, Odisha", "A temple dedicated to Surya, designed in the form of an immense stone chariot."),
    Monument("alai_darwaza", "Alai Darwaza", "New Delhi", "The southern gateway to the Quwwat-ul-Islam mosque, built during the reign of Alauddin Khalji."),
    Monument("alai_minar", "Alai Minar", "New Delhi", "The unfinished base of a tower begun by Alauddin Khalji in the Qutb complex."),
    Monument("basilica_of_bom_jesus", "Basilica of Bom Jesus", "Old Goa, Goa", "A Jesuit church that houses the remains of Saint Francis Xavier."),
    Monument("charminar", "Charminar", "Hyderabad, Telangana", "A four-minaret landmark commissioned by Muhammad Quli Qutb Shah when Hyderabad was founded."),
    Monument("golden temple", "Golden Temple", "Amritsar, Punjab", "Harmandir Sahib is a Sikh gurdwara set within Amrit Sarovar."),
    Monument("hawa mahal pics", "Hawa Mahal", "Jaipur, Rajasthan", "A palace façade commissioned by Sawai Pratap Singh, distinguished by its many small windows."),
    Monument("iron_pillar", "Iron Pillar of Delhi", "New Delhi", "An early historic iron pillar in the Qutb complex, noted for its resistance to corrosion."),
    Monument("jamali_kamali_tomb", "Jamali Kamali Tomb", "New Delhi", "A tomb and mosque near Mehrauli associated with the Sufi poet Jamali."),
    Monument("lotus_temple", "Lotus Temple", "New Delhi", "A Bahá’í House of Worship designed in the form of an open lotus."),
    Monument("mysore_palace", "Mysore Palace", "Mysuru, Karnataka", "The historic seat of the Wadiyar dynasty, rebuilt in the Indo-Saracenic style."),
    Monument("not_monument", "Non-monument"),
    Monument("qutub_minar", "Qutb Minar", "New Delhi", "A sandstone minaret whose construction began under Qutb al-Din Aibak and continued under later rulers."),
    Monument("tajmahal", "Taj Mahal", "Agra, Uttar Pradesh", "A Mughal mausoleum commissioned by Shah Jahan in memory of Mumtaz Mahal."),
    Monument("tanjavur temple", "Brihadisvara Temple", "Thanjavur, Tamil Nadu", "A Chola temple dedicated to Shiva, commissioned by Rajaraja I."),
    Monument("victoria memorial", "Victoria Memorial", "Kolkata, West Bengal", "A marble memorial to Queen Victoria that now houses a museum."),
)
