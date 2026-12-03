# Import python packages
import streamlit as st
import requests
from snowflake.snowpark.functions import col

# Write directly to the app
st.title(":cup_with_straw: Customize Your Smoothie! :cup_with_straw:")

st.write(
    """Choose the fruits you want in your custom Smoothie!
    """
)

name_on_order = st.text_input('Name on Smoothie')

st.write('The name on your Smoothie will be', name_on_order)

# Connect to Snowflake
cnx = st.connection("snowflake")
session = cnx.session()

# Retrieve fruit options including SEARCH_ON
my_dataframe = session.table(
    "smoothies.public.fruit_options"
).select(col('FRUIT_NAME'), col('SEARCH_ON'))

# Convert Snowpark DataFrame to Pandas DataFrame
pd_df = my_dataframe.to_pandas()

# Uncomment to display fruit options for debugging
# st.dataframe(pd_df, use_container_width=True)

# Convert Pandas DataFrame to a Python list
fruit_options = pd_df['FRUIT_NAME'].tolist()

# Allow selection of up to 5 ingredients
ingredients_list = st.multiselect(
    'Choose up to 5 ingredients:',
    fruit_options,
    max_selections=5
)

if ingredients_list:

    # Combine selected ingredients
    ingredients_string = ''

    for fruit_chosen in ingredients_list:
        ingredients_string += fruit_chosen + ' '

    # Display selected ingredients
    st.write(ingredients_string)

    # Retrieve nutrition information for each selected fruit
    for fruit_chosen in ingredients_list:

        st.subheader(fruit_chosen + ' Nutrition Information')

        # Retrieve SEARCH_ON value for selected fruit
        search_on = pd_df.loc[
            pd_df['FRUIT_NAME'] == fruit_chosen,
            'SEARCH_ON'
        ].iloc[0]

        # Uncomment to display SEARCH_ON for debugging
        # st.write('The search value for', fruit_chosen, 'is', search_on)

        # Build API URL using SEARCH_ON
        fruit_url = (
            f"https://my.smoothiefroot.com/api/fruit/{search_on}"
        )

        try:
            # Call SmoothieFroot API
            smoothiefroot_response = requests.get(
                fruit_url,
                timeout=10
            )

            # Check API response
            smoothiefroot_response.raise_for_status()

            # Convert response to JSON
            fruit_data = smoothiefroot_response.json()

            # Display nutrition information
            st.dataframe(
                data=fruit_data,
                use_container_width=True
            )

        except requests.exceptions.RequestException as e:

            st.warning(
                f"Unable to retrieve nutrition information for "
                f"{fruit_chosen}: {e}"
            )

        except ValueError:

            st.warning(
                f"Nutrition information for {fruit_chosen} "
                f"was not returned in a valid JSON format."
            )

    # Submit order
    time_to_insert = st.button('Submit Order')

    if time_to_insert:

        if not name_on_order.strip():

            st.warning("Please enter a name for your order.")

        else:

            # Insert order into Snowflake
            my_insert_stmt = """
                INSERT INTO smoothies.public.orders
                (ingredients, name_on_order)
                VALUES (?, ?)
            """

            session.sql(
                my_insert_stmt,
                params=[ingredients_string, name_on_order]
            ).collect()

            st.success(
                f"Your Smoothie is ordered, {name_on_order}!",
                icon="✅"
            )
