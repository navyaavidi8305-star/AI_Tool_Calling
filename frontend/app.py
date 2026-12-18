import os
from pathlib import Path
from html import escape

import requests
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv


# ============================================================
# 1. CONFIGURATION
# ============================================================

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")

BACKEND_URL = os.getenv(
    "BACKEND_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

st.set_page_config(
    page_title="AI Tool Calling Dashboard",
    page_icon="🤖",
    layout="wide"
)


# ============================================================
# 2. SESSION STATE
# ============================================================

if "history" not in st.session_state:
    st.session_state.history = []

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"


# ============================================================
# 3. CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>
    .stApp {
        background-color: #f8fafc;
    }

    .block-container {
        padding-top: 2rem;
    }

    div.stButton > button {
        border-radius: 8px;
        font-weight: 600;
        min-height: 44px;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 4. HELPER FUNCTIONS
# ============================================================

def save_history(tool_name, query, result):
    """Save a tool execution in the current Streamlit session."""
    st.session_state.history.insert(
        0,
        {
            "tool": tool_name,
            "query": query,
            "result": result
        }
    )


def display_search_results(data):
    """Display Tavily search results in a readable format."""
    results_data = data.get("results", [])

    if isinstance(results_data, dict):
        results_data = results_data.get("results", [])

    if isinstance(results_data, list) and results_data:
        for index, item in enumerate(results_data, start=1):
            if not isinstance(item, dict):
                continue

            title = item.get("title", f"Result {index}")
            url = item.get("url", "")
            content = item.get(
                "content",
                item.get("snippet", "")
            )

            with st.expander(f"{index}. {title}"):
                st.write(content)

                if url:
                    st.markdown(f"[Open website]({url})")
    else:
        st.json(data)


def show_api_error(error):
    """Show a useful message from a failed HTTP response."""
    try:
        details = error.response.json()
        message = details.get(
            "detail",
            details.get("message", str(error))
        )
    except Exception:
        message = str(error)

    st.error(message)


# ============================================================
# 5. WEB SEARCH DIALOG
# ============================================================

@st.dialog("🌐 Web Search Tool", width="large")
def open_web_search_dialog():
    st.write(
        "Search the internet using your Web Search tool."
    )

    query = st.text_input(
        "What do you want to search?",
        placeholder="Example: Latest Java programming features",
        key="dialog_web_search_query"
    )

    if st.button(
        "Execute Web Search",
        type="primary",
        use_container_width=True,
        key="dialog_execute_web_search"
    ):
        if not query.strip():
            st.warning("Please enter a search query.")
            return

        with st.spinner("Searching the web..."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/api/web-search",
                    json={"query": query.strip()},
                    timeout=60
                )
                response.raise_for_status()
                data = response.json()

                if data.get("status") == "success":
                    st.success("Web search completed!")
                    display_search_results(data)
                    save_history("Web Search", query.strip(), data)
                else:
                    st.error(
                        data.get("message", "Web search failed.")
                    )

            except requests.HTTPError as error:
                show_api_error(error)
            except requests.RequestException as error:
                st.error(f"Backend connection error: {error}")


# ============================================================
# 6. DATABASE EXPLORER DIALOG
# ============================================================

@st.dialog("🗄️ Database Tool", width="large")
def open_database_dialog():
    st.write(
        "Search restaurants stored in your Supabase database "
        "and explore the database tables."
    )

    # --------------------------------------------------------
    # RESTAURANT SEARCH
    # --------------------------------------------------------
    st.subheader("🍽️ Search Restaurants")

    with st.popover("ℹ️ How does restaurant search work?"):
        st.write(
            "Enter a city, area, landmark, or address. "
            "The application finds its map location and searches "
            "your Supabase database for matching restaurants."
        )
        st.write(
            "Search radius means how far from that location to look. "
            "Minimum rating and reviews help filter the results."
        )
        st.info(
            "Results come only from restaurants saved in your database. "
            "This is not an internet-wide restaurant search."
        )

    with st.form("database_dialog_restaurant_search"):
        location = st.text_input(
            "Where should we search?",
            placeholder="Example: Hyderabad, Banjara Hills, or Bengaluru",
            help="Enter a city, neighbourhood, landmark, or full address."
        )

        col1, col2 = st.columns(2)

        with col1:
            radius_option = st.selectbox(
                "Search distance",
                ["1 km", "2 km", "5 km", "10 km", "20 km", "50 km"],
                index=None,
                placeholder="Choose a search distance",
                help="How far from your chosen location should we look?"
            )

            rating_option = st.selectbox(
                "Minimum restaurant rating",
                [
                    "Any rating",
                    "3.0 stars and above",
                    "3.5 stars and above",
                    "4.0 stars and above",
                    "4.5 stars and above",
                    "4.8 stars and above"
                ],
                index=None,
                placeholder="Choose a minimum rating",
                help="Only show restaurants with at least this rating."
            )

        with col2:
            reviews_option = st.selectbox(
                "Minimum customer reviews",
                [
                    "Any number of reviews",
                    "At least 100 reviews",
                    "At least 500 reviews",
                    "At least 1,000 reviews",
                    "At least 5,000 reviews"
                ],
                index=None,
                placeholder="Choose minimum reviews",
                help="Only show restaurants with at least this many reviews."
            )

            st.caption(
                "Tip: Choose 'Any' to avoid filtering by rating or reviews."
            )

        search_submitted = st.form_submit_button(
            "🔍 Search Restaurants",
            type="primary",
            use_container_width=True
        )

    radius_mapping = {
        "1 km": 1000,
        "2 km": 2000,
        "5 km": 5000,
        "10 km": 10000,
        "20 km": 20000,
        "50 km": 50000
    }

    rating_mapping = {
        "Any rating": 0.0,
        "3.0 stars and above": 3.0,
        "3.5 stars and above": 3.5,
        "4.0 stars and above": 4.0,
        "4.5 stars and above": 4.5,
        "4.8 stars and above": 4.8
    }

    reviews_mapping = {
        "Any number of reviews": 0,
        "At least 100 reviews": 100,
        "At least 500 reviews": 500,
        "At least 1,000 reviews": 1000,
        "At least 5,000 reviews": 5000
    }

    if search_submitted:
        if not location.strip():
            st.warning("Please enter a city or location first.")
        elif not radius_option or not rating_option or not reviews_option:
            st.warning("Please choose a search distance, minimum rating, and minimum reviews.")
        else:
            try:
                # Step 1: Convert the user-friendly location to coordinates.
                with st.spinner("Finding that location..."):
                    geo_response = requests.post(
                        f"{BACKEND_URL}/api/geocode",
                        json={"location": location.strip()},
                        timeout=25
                    )
                    geo_response.raise_for_status()
                    geo_data = geo_response.json()

                if geo_data.get("status") != "success":
                    st.error(
                        geo_data.get(
                            "message",
                            "We could not find that location. Try a nearby area or landmark."
                        )
                    )
                else:
                    latitude = geo_data["latitude"]
                    longitude = geo_data["longitude"]

                    st.success(
                        f"Location found: {geo_data.get('location', location)}"
                    )

                    # Step 2: Search the user's Supabase database.
                    payload = {
                        "latitude": latitude,
                        "longitude": longitude,
                        "radius": radius_mapping[radius_option],
                        "minimum_rating": rating_mapping[rating_option],
                        "minimum_reviews": reviews_mapping[reviews_option]
                    }

                    with st.spinner("Searching your restaurant database..."):
                        db_response = requests.post(
                            f"{BACKEND_URL}/api/database-call",
                            json=payload,
                            timeout=30
                        )
                        db_response.raise_for_status()
                        result_data = db_response.json()

                    if result_data.get("status") == "success":
                        restaurants = result_data.get("results", [])

                        st.success("Database search completed!")
                        st.metric(
                            "Restaurants found",
                            result_data.get("count", len(restaurants))
                        )
                        st.caption(
                            f"Search location: {geo_data.get('location', location)}"
                        )

                        if restaurants:
                            st.dataframe(
                                restaurants,
                                use_container_width=True,
                                hide_index=True
                            )
                        else:
                            st.info(
                                "No matching restaurants were found in your database. "
                                "Try a larger search distance or lighter filters. "
                                "Also check whether your database contains restaurants "
                                "near the selected city."
                            )

                        save_history(
                            "Database Call",
                            location.strip(),
                            result_data
                        )
                    else:
                        st.error(
                            result_data.get(
                                "message",
                                "Restaurant database search failed."
                            )
                        )

            except requests.HTTPError as error:
                show_api_error(error)
            except requests.RequestException as error:
                st.error(f"Backend connection error: {error}")
            except (KeyError, TypeError, ValueError) as error:
                st.error(f"Unexpected response from the backend: {error}")

    # --------------------------------------------------------
    # DATABASE TABLE EXPLORER
    # --------------------------------------------------------
    st.divider()
    st.subheader("🗂️ Explore Database Tables")
    st.caption(
        "Table names are visible below. Hover over a table card "
        "to reveal its columns and data types."
    )

    try:
        schema_response = requests.get(
            f"{BACKEND_URL}/api/database-schema",
            timeout=20
        )
        schema_response.raise_for_status()
        schema_data = schema_response.json()

        if schema_data.get("status") != "success":
            st.error(schema_data.get("message", "Unable to load database schema."))
        else:
            tables = schema_data.get("tables", [])

            if not tables:
                st.info("No tables were found in the public schema.")
            else:
                st.metric("Total database tables", len(tables))

                # Escape every database-provided value before placing it in HTML.
                table_cards = []
                for table in tables:
                    raw_name = str(table.get("table_name", "Unknown table"))
                    safe_name = escape(raw_name)
                    columns = table.get("columns", []) or []
                    column_rows = "".join(
                        "<div class='db-column-row'>"
                        f"<span>{escape(str(column.get('column_name', '')))}</span>"
                        f"<span class='db-column-type'>{escape(str(column.get('data_type', '')))}</span>"
                        "</div>"
                        for column in columns
                    )
                    if not column_rows:
                        column_rows = "<div class='db-empty'>No columns returned.</div>"

                    table_cards.append(
                        "<div class='db-table-item' tabindex='0' role='group' aria-label='"
                        + safe_name
                        + "'>"
                        "<div class='db-table-name'><span class='db-icon'>▤</span>"
                        f"<span>{safe_name}</span>"
                        "<span class='db-hint'>Hover to view columns</span></div>"
                        "<div class='db-columns-panel'>"
                        f"<div class='db-panel-title'>Columns in {safe_name}</div>"
                        "<div class='db-column-header'><span>Column name</span><span>Data type</span></div>"
                        + column_rows
                        + "</div></div>"
                    )

                explorer_html = """
                <!DOCTYPE html>
                <html>
                <head>
                <meta charset="utf-8">
                <style>
                    * { box-sizing: border-box; }
                    html, body { margin: 0; padding: 0; width: 100%; background: transparent; }
                    body { font-family: Arial, sans-serif; color: #172033; }
                    .db-table-list {
                        display: grid;
                        grid-template-columns: repeat(auto-fit, minmax(245px, 1fr));
                        gap: 12px;
                        padding: 5px 3px 12px;
                    }
                    .db-table-item { min-width: 0; position: relative; }
                    .db-table-name {
                        min-height: 54px; display: flex; align-items: center; gap: 10px;
                        padding: 13px 14px; border: 1px solid #d8e0ea;
                        border-radius: 10px; background: #fff; color: #172033;
                        font-size: 14px; font-weight: 650; cursor: pointer;
                        transition: border-color .15s ease, background .15s ease;
                    }
                    .db-table-item:hover .db-table-name,
                    .db-table-item:focus .db-table-name {
                        border-color: #3b82f6; background: #eff6ff;
                    }
                    .db-icon { color: #2563eb; font-size: 18px; }
                    .db-hint { margin-left: auto; color: #64748b; font-size: 10px; font-weight: 400; }
                    /* The details are in normal document flow, so the iframe does not clip a floating tooltip. */
                    .db-columns-panel {
                        display: none; margin-top: 7px; padding: 12px;
                        border: 1px solid #93c5fd; border-radius: 10px;
                        background: #f8fbff; box-shadow: 0 5px 16px rgba(15,23,42,.10);
                    }
                    .db-table-item:hover .db-columns-panel,
                    .db-table-item:focus .db-columns-panel,
                    .db-table-item:focus-within .db-columns-panel { display: block; }
                    .db-panel-title { color: #1d4ed8; font-size: 13px; font-weight: 700; margin-bottom: 9px; }
                    .db-column-header, .db-column-row {
                        display: grid; grid-template-columns: 1.4fr 1fr; gap: 10px;
                        padding: 7px 5px; border-bottom: 1px solid #e5eaf1;
                        font-size: 12px; overflow-wrap: anywhere;
                    }
                    .db-column-header { color: #64748b; font-weight: 700; background: #eef4fb; }
                    .db-column-type { color: #475569; text-align: right; }
                    .db-empty { color: #64748b; font-size: 12px; padding: 7px 4px; }
                </style>
                </head>
                <body><div class="db-table-list">
                """ + "".join(table_cards) + """</div></body></html>
                """

                # A larger iframe gives the expanded hover content room to appear.
                components.html(
                    explorer_html,
                    height=min(900, max(260, len(tables) * 190 + 40)),
                    scrolling=True
                )

    except requests.HTTPError as error:
        show_api_error(error)
    except requests.RequestException as error:
        st.error(f"Could not load database schema: {error}")
    except (TypeError, ValueError) as error:
        st.error(f"Unexpected database schema response: {error}")


# ============================================================
# 7. SIDEBAR NAVIGATION
# ============================================================

st.sidebar.title("🤖 AI Tool Calling")
st.sidebar.caption("Manual Tool Execution Platform")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Web Search",
        "Database Call",
        "History",
        "Settings"
    ],
    key="page"
)

st.sidebar.divider()
st.sidebar.caption("Backend API")
st.sidebar.code(BACKEND_URL)


# ============================================================
# 8. DASHBOARD
# ============================================================

if page == "Dashboard":
    st.title("AI Tool Calling Dashboard")

    st.write(
        "Choose a tool to execute it manually. "
        "Each tool opens in its own dialog."
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🌐 Web Search")
        st.write(
            "Search the internet and retrieve relevant information "
            "using Tavily."
        )

        if st.button(
            "Open Web Search Tool",
            use_container_width=True,
            key="dashboard_open_web_search"
        ):
            open_web_search_dialog()

    with col2:
        st.subheader("🗄️ Database Call")
        st.write(
            "Explore your Supabase tables and inspect their columns."
        )

        if st.button(
            "Open Database Tool",
            use_container_width=True,
            key="dashboard_open_database"
        ):
            open_database_dialog()


# ============================================================
# 9. WEB SEARCH PAGE
# ============================================================

elif page == "Web Search":
    st.title("🌐 Web Search Tool")
    st.write(
        "Enter a search query and execute the Web Search tool."
    )
    st.divider()

    query = st.text_input(
        "Search query",
        placeholder="Example: Latest Java programming features",
        key="web_search_page_query"
    )

    if st.button(
        "Execute Web Search",
        type="primary",
        use_container_width=True,
        key="web_search_page_execute"
    ):
        if not query.strip():
            st.warning("Please enter a search query.")
        else:
            with st.spinner("Searching the web..."):
                try:
                    response = requests.post(
                        f"{BACKEND_URL}/api/web-search",
                        json={"query": query.strip()},
                        timeout=60
                    )
                    response.raise_for_status()
                    data = response.json()

                    if data.get("status") == "success":
                        st.success("Web search completed!")
                        display_search_results(data)
                        save_history("Web Search", query.strip(), data)
                    else:
                        st.error(
                            data.get("message", "Web search failed.")
                        )

                except requests.HTTPError as error:
                    show_api_error(error)
                except requests.RequestException as error:
                    st.error(f"Backend connection error: {error}")


# ============================================================
# 10. DATABASE CALL PAGE - USER-FRIENDLY LOCATION SEARCH
# ============================================================

elif page == "Database Call":
    st.title("🍽️ Find Restaurants Near You")
    st.write(
        "Enter a location and choose your preferences. "
        "You do not need to know latitude or longitude."
    )
    st.divider()

    st.subheader("📍 Choose your location")

    location = st.text_input(
        "Where do you want to find restaurants?",
        placeholder="Example: Hyderabad, Telangana",
        key="restaurant_location"
    )

    st.caption(
        "Enter a city, area, landmark, or complete address."
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📏 Search distance")

        with st.popover("ℹ️ What does this mean?"):
            st.write(
                "Choose how far from your selected location "
                "we should search for restaurants."
            )
            st.write(
                "For example, 5 km means restaurants within "
                "approximately 5 kilometres."
            )

        radius_option = st.selectbox(
            "How far should we search?",
            ["1 km", "2 km", "5 km", "10 km", "20 km", "50 km"],
            index=None,
            placeholder="Choose a search distance",
            key="restaurant_radius"
        )

    with col2:
        st.markdown("### ⭐ Restaurant rating")

        with st.popover("ℹ️ What does this mean?"):
            st.write(
                "Choose the minimum customer rating you want. "
                "For example, 4 stars means 4.0 or above."
            )

        rating_option = st.selectbox(
            "What rating do you prefer?",
            [
                "Any rating",
                "3.0 stars and above",
                "3.5 stars and above",
                "4.0 stars and above",
                "4.5 stars and above",
                "4.8 stars and above"
            ],
            index=None,
            placeholder="Choose a minimum rating",
            key="restaurant_rating"
        )

    st.divider()
    st.markdown("### 👥 Customer reviews")

    with st.popover("ℹ️ What does this mean?"):
        st.write(
            "Choose the minimum number of customer reviews "
            "a restaurant should have. Choose Any number to "
            "include restaurants regardless of review count."
        )

    reviews_option = st.selectbox(
        "How many reviews should a restaurant have?",
        [
            "Any number of reviews",
            "At least 100 reviews",
            "At least 500 reviews",
            "At least 1,000 reviews",
            "At least 5,000 reviews"
        ],
        index=None,
        placeholder="Choose minimum reviews",
        key="restaurant_reviews"
    )

    radius_mapping = {
        "1 km": 1000,
        "2 km": 2000,
        "5 km": 5000,
        "10 km": 10000,
        "20 km": 20000,
        "50 km": 50000
    }

    rating_mapping = {
        "Any rating": 0.0,
        "3.0 stars and above": 3.0,
        "3.5 stars and above": 3.5,
        "4.0 stars and above": 4.0,
        "4.5 stars and above": 4.5,
        "4.8 stars and above": 4.8
    }

    reviews_mapping = {
        "Any number of reviews": 0,
        "At least 100 reviews": 100,
        "At least 500 reviews": 500,
        "At least 1,000 reviews": 1000,
        "At least 5,000 reviews": 5000
    }

    st.divider()

    if st.button(
        "🔍 Find Restaurants",
        type="primary",
        use_container_width=True,
        key="find_restaurants"
    ):
        if not location.strip():
            st.warning("Please enter a city or location first.")
        elif not radius_option or not rating_option or not reviews_option:
            st.warning("Please choose a search distance, minimum rating, and minimum reviews.")
        else:
            try:
                # Step 1: Convert the entered address into coordinates.
                with st.spinner("Finding your location..."):
                    geo_response = requests.post(
                        f"{BACKEND_URL}/api/geocode",
                        json={"location": location.strip()},
                        timeout=25
                    )
                    geo_response.raise_for_status()
                    geo_data = geo_response.json()

                if geo_data.get("status") != "success":
                    st.error("Could not find this location.")
                else:
                    latitude = geo_data["latitude"]
                    longitude = geo_data["longitude"]

                    st.success(
                        f"Location found: {geo_data['location']}"
                    )

                    # Step 2: Send the coordinates and filters to Supabase.
                    payload = {
                        "latitude": latitude,
                        "longitude": longitude,
                        "radius": radius_mapping[radius_option],
                        "minimum_rating": rating_mapping[rating_option],
                        "minimum_reviews": reviews_mapping[reviews_option]
                    }

                    with st.spinner(
                        "Searching for nearby restaurants..."
                    ):
                        db_response = requests.post(
                            f"{BACKEND_URL}/api/database-call",
                            json=payload,
                            timeout=30
                        )
                        db_response.raise_for_status()
                        data = db_response.json()

                    if data.get("status") == "success":
                        restaurants = data.get("results", [])

                        st.success("Restaurant search completed!")

                        st.metric(
                            "Restaurants found",
                            data.get("count", len(restaurants))
                        )

                        st.caption(
                            f"Search location: {geo_data['location']}"
                        )

                        if restaurants:
                            st.subheader("🍽️ Search results")
                            st.dataframe(
                                restaurants,
                                use_container_width=True,
                                hide_index=True
                            )
                        else:
                            st.info(
                                "No restaurants matched your location "
                                "and preferences. Try increasing the "
                                "search distance or changing the filters."
                            )

                        save_history(
                            "Database Call",
                            location.strip(),
                            data
                        )
                    else:
                        st.error(
                            data.get(
                                "message",
                                "Database search failed."
                            )
                        )

            except requests.HTTPError as error:
                show_api_error(error)
            except requests.RequestException as error:
                st.error(f"Connection error: {error}")


# ============================================================
# 11. EXECUTION HISTORY
# ============================================================

elif page == "History":
    st.title("📜 Execution History")
    st.write(
        "View the tools you have executed during this session."
    )
    st.divider()

    if st.session_state.history:
        for index, item in enumerate(
            st.session_state.history,
            start=1
        ):
            with st.expander(
                f"{index}. {item['tool']} — {item['query']}"
            ):
                st.json(item["result"])

        if st.button(
            "Clear History",
            key="clear_history"
        ):
            st.session_state.history = []
            st.rerun()
    else:
        st.info("No tool executions available yet.")


# ============================================================
# 12. SETTINGS
# ============================================================

elif page == "Settings":
    st.title("⚙️ Settings")
    st.write("Check your application and backend connection.")
    st.divider()

    st.text_input(
        "Backend URL",
        value=BACKEND_URL,
        disabled=True,
        key="settings_backend_url"
    )

    if st.button(
        "Check Backend Health",
        type="primary",
        key="check_backend_health"
    ):
        try:
            response = requests.get(
                f"{BACKEND_URL}/api/health",
                timeout=10
            )
            response.raise_for_status()

            st.success("Backend is connected successfully!")
            st.json(response.json())

        except requests.HTTPError as error:
            show_api_error(error)
        except requests.RequestException as error:
            st.error(f"Backend connection failed: {error}")
