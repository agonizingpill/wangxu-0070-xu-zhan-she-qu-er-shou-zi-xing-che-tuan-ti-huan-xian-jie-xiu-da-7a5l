"""Reproducible fixture for one social ride and workshop observations."""


def seed(conn):
    with conn.cursor() as cursor:
        cursor.executemany("INSERT INTO rides VALUES(%s,%s,%s,%s) ON CONFLICT DO NOTHING", [
            ("RIDE-HILL", "Hill foot circle", "2026-12-19", "2026-12-20"),
        ])
        cursor.executemany("INSERT INTO spares VALUES(%s,%s,%s,%s) ON CONFLICT DO NOTHING", [
            ("SPARE-V9", "regular", "LOOK-202", "2026-12-10"), ("SPARE-V8", "regular", "LOOK-203", "2026-12-11"),
            ("SPARE-V2", "compact", "LOOK-204", "2026-12-10"), ("SPARE-V1", "regular", "LOOK-205", "2026-09-20"),
        ])
        cursor.executemany(
            "INSERT INTO repairs(code,rider,own_bike,ride,admitted,kind,fit) VALUES(%s,%s,%s,%s,%s,%s,%s) "
            "ON CONFLICT DO NOTHING", [
                ("REP-A16", "RIDER-TANG", "BIKE-ALSO", "RIDE-HILL", "2026-12-10", "rack", "regular"),
                ("REP-A17", "RIDER-CHEN", "BIKE-CHARL", "RIDE-HILL", "2026-12-10", "rack", "regular"),
                ("REP-A18", "RIDER-TANG", "BIKE-BLUE", "RIDE-HILL", "2026-12-10", "rack", "regular"),
            ],
        )
        samples = [(f"RS-{n:02}", "rack", 2+n%7, n not in {2,4,9,16}) for n in range(24)]
        cursor.executemany("INSERT INTO repair_history VALUES(%s,%s,%s,%s) ON CONFLICT DO NOTHING",samples)
