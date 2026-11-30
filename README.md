# ArchaeoMap
#### Video Demo: https://youtu.be/7hX6dioFk_w
#### Description:

## Introduction

**ArchaeoMap** is a web application which enables users to investigate and analyse the archaeology of the Italian island of Sardinia. Developed as part of Harvard's CS50x course, the website comprises a geographical information system along with features to support individual investigation, and for members of the public to upload and share archaeological site data.

Sardinia has an extensive and diverse archaeology, from prehistoric sites including Neolithic tombs (*Domus de Janas*), megaliths, and Bronze Age Nuragic architecture (*Nuraghi*), Giants' Tombs, and Sacred Wells. Later periods include Phoenician/Punic and Roman, and then Medieval communities. ArchaeoMap utilises a relational database to produce an online searchable and sortable database of Sardinian archaeological sites. Users can identify locations on an interactive map, examine associated historical and geographical information, record their own investigation history, and add further sites to the database. Furthermore, users can engage in a geography quiz to test their understanding of Sardinian location information.

---

## Features

### 1. Interactive Map and Search Functionality
On the home page, a dual display is provided including a live search sidebar and an expansive interactive map of Sardinia. Map-switching functionality is available between topographical and satellite views. Pop-up windows provide specific information for each archaeological site, and selecting an item within the sidebar instantly re-centres and zooms in on the corresponding site. Asynchronous search functionality is enabled through the JavaScript `fetch()` API, which communicates with a JSON API route at `/api/sites`. This allows users to dynamically search for sites by name, town, and description, and filter sites by type and period—all without having to refresh the page.

### 2. Site Information and Investigation Log
Each site has its own dedicated page available at `/site/<site_id>` providing historical information and badges indicating the site's type and period. Further details include the relevant town, precise decimal coordinates, and an image thumbnail. Signed-in users can update their **Investigation Log** for each site—designating whether they have visited or wish to visit a site and adding bespoke comments (for example, opening times, site conditions, and reflections).

### 3. User Profile and Statistics
A user's profile can be accessed at `/profile`. This includes an indicator of how many of the total listed archaeological sites they have investigated. Data is presented visually through a progress bar in the format of `Visited Sites / Total Listed Sites`. The profile includes the user's **Visited** and **Wishlist** site lists together with relevant comments, as well as a table summarising their most recent Geography Quiz results.

### 4. Upload of New Sites and Map-Based Coordinate Identification
Users can add further sites to the database at `/add_site`. Rather than requiring users to identify and manually input latitude and longitude data, a clickable interactive map is included on the upload form. Users can click on the map to add a marker, which automatically fills in the relevant latitude and longitude fields to five decimal places.

### 5. Geography Quiz
Accessible at `/quiz`, this feature comprises five interactive quiz rounds. In each round, a randomly selected site from the database is shown on a non-labelled physical map of Sardinia, along with its type and period. Players click on where they think the site is situated. Subsequently, the backend analyses the guess against the true coordinates using the **Haversine formula** to precisely determine the great-circle distance (in km) between them. Players score up to 1,000 points per round (with 10 points lost for every kilometre of error). A dashed line graphically represents the distance between the guessed and correct locations. Users who are signed in can store their final quiz score within the database.

---

## Project Files

* **`app.py`**: The Flask backend of the project. It manages filesystem-based user authentication and connects to the SQLite database (`archaeology.db`) using Harvard's CS50 SQL library. Page and JSON API routes are set up for the home page, individual site pages, site upload, profile, and quiz, as well as for registration, login, and logout functionality. Input, coordinate, and password validation are implemented, and the `werkzeug.security` module is used for password hashing.
* **`helpers.py`**: Defines utility functions imported into `app.py`. These include the `@login_required` decorator for restricting access to certain pages to authenticated users, and the `haversine(lat1, lon1, lat2, lon2)` function, which determines the distance (in km) between two sets of coordinates on a sphere.
* **`schema.sql`**: Describes the relational database structure and specifies initial seed data comprising twelve authentic Sardinian archaeological sites (*Su Nuraxi di Barumini*, *Sacred Well of Santa Cristina*, *Tharros*, *Mont'e Prama*, *Nora*, *Anghelu Ruju*, *Nuraghe Santu Antine*, *Coddu Vecchiu*, *Monte d'Accoddi*, *Nuraghe Losa*, *Temple of Antas*, and the *Roman Amphitheatre of Cagliari*). Four tables—`users`, `sites`, `user_sites`, and `quiz_scores`—are defined alongside composite primary keys, `CHECK` constraints for site status, and foreign keys. Indexes are created on the `category`, `era`, and `user_id` fields to improve search efficiency.
* **`archaeology.db`**: The SQLite database produced from `schema.sql`, storing user, site, investigation log, and quiz data.
* **`static/map.js`**: JavaScript code that instantiates the primary Leaflet map and configures Esri tile layers. This file also communicates with the `/api/sites` route in response to user searches, generates map markers and pop-ups, and coordinates map and sidebar interactivity.
* **`static/styles.css`**: Custom CSS rules layered above Bootstrap 5, including styling for map and sidebar height (`100vh`), mobile-responsive design, card hover effects, and image aspect-ratio settings.
* **`templates/`**: Jinja2 HTML templates inheriting from `layout.html`:
  * `layout.html`: Imports Bootstrap 5, Leaflet.js, and the custom CSS file, and incorporates a responsive navigation bar and collapsible notification alerts.
  * `index.html`: Contains the search and filter controls, the dynamic list of sites, and the main map container.
  * `site.html`: Provides detailed site information, a minimap, and the Investigation Log form.
  * `add_site.html`: Includes the site upload form and interactive map for identifying and inputting coordinates.
  * `profile.html`: Presents user statistics, lists of visited and wishlist sites, and past quiz results.
  * `quiz.html`: Delivers the interactive quiz with live scoring and graphical illustration of guess-to-actual site distance.
  * `login.html` and `register.html`: Forms for user login and registration.

---

## Design and Technical Decisions

### 1. Map Tiles
Whilst working in GitHub Codespaces, standard OpenStreetMap tile servers returned `403 Access blocked` errors for requests originating from Codespaces preview subdomains. Likewise, CARTO tiles required API keys for external referrers. To guarantee seamless, key-free map rendering across all environments, Esri ArcGIS REST map tile services (`World_Topo_Map`, `World_Imagery`, and `World_Physical_Map`) were adopted. In particular, `World_Physical_Map` omits contemporary town names, preventing players from simply reading municipality names off the map during the Geography Quiz.

### 2. Database Normalisation
By implementing a junction table (`user_sites`) with a composite primary key of `(user_id, site_id)`, redundant data is avoided. Multiple users can therefore independently maintain their own investigation statuses and comments for a shared catalogue of sites.
