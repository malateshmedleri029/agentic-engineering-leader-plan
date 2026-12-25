import sqlite3

db = sqlite3.connect("data/network.db")
rows = db.execute("""
  SELECT e.area, substr(e.happened, 1, 10), COUNT(c.id), COALESCE(SUM(c.estimate), 0), SUM(c.status = 'needs_person'),
         ROUND(AVG((julianday(c.known) - julianday(c.happened)) * 24), 1)
  FROM events e LEFT JOIN claims c ON c.event = e.id GROUP BY e.id ORDER BY 4 DESC""").fetchall()
print(f"{'area':28}{'storm day':12}{'claims':>7}{'estimated':>12}{'with a person':>15}{'hours to know':>15}")
for area, day, claims, dollars, people, hours in rows:
    print(f"{area[:26]:28}{day:12}{claims:>7}{dollars:>12,.0f}{people or 0:>15}{hours or 0:>15}")
print("\nThese are early estimates. They change as adjusters visit.")
