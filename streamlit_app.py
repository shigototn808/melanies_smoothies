# Import python packages
import streamlit as st
import requests
from snowflake.snowpark.functions import col

# Write directly to the app
st.title(":cup_with_straw: Customize Your Smoothie! :cup_with_straw:")

st.write("Choose the fruits you want in your custom Smoothie!")

# Retrieve watermelon information from SmoothieFroot API
smoothiefroot_response = requests.get(
    "https://my.smoothiefroot.com/api/fruit/watermelon"
)

st.text(smoothiefroot_response)

# Customer name
name_on_order = st.text_input("Name on Smoothie")

st.write("The name on your Smoothie will be", name_on_order)

# Connect to Snowflake
cnx = st.connection("snowflake")
session = cnx.session()

# Retrieve fruit options
my_dataframe = session.table(
    "smoothies.public.fruit_options"
).select(col("FRUIT_NAME"))

# Convert Snowpark DataFrame to a Python list
fruit_options = [
    row["FRUIT_NAME"]
    for row in my_dataframe.collect()
]

# Allow selection of up to 5 ingredients
ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    fruit_options,
    max_selections=5
)

if ingredients_list:

    # Combine selected ingredients
    ingredients_string = " ".join(ingredients_list)

    st.write(ingredients_string)

    # Submit order
    time_to_insert = st.button("Submit Order")

    if time_to_insert:

        if not name_on_order.strip():
            st.warning("Please enter a name for your order.")

        else:
            # Insert order using parameterized SQL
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
