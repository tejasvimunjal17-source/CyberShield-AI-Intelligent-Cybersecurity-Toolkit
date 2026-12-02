"""Cyber Learning Streak: pure logic (no Streamlit import).

calc.py    calendar-day maths: timezone resolution, streak length, the Monday-to-Sunday week row, messages.
service.py session-state logic: recording qualifying activity, merging what the browser reports, deciding what to write back.

Persistence is the browser's localStorage, reached through components/streak_bridge (a tiny custom Streamlit
component with no pip dependency). Nothing here talks to a server or a database.
"""
