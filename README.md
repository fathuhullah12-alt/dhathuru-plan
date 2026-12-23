# Dhathuru Plan

Plan island trips and picnics together with family and friends.

- `prototype/index.html`: the whole app in one page. On its own, it keeps trips on one phone.
- `website/schema.sql`: the Supabase part, where shared trips are saved. The table is closed; the app only uses the four `dhathuru_` functions.
- `website/build.py`: makes the online page from the app: `python3 website/build.py <supabase url> <publishable key> .`
- `index.html`, `sw.js` and `icon.png`: the finished website, shown by GitHub Pages.
