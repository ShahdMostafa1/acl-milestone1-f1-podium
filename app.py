from pathlib import Path

import pandas as pd
import requests
import streamlit as st
from dotenv import dotenv_values

config = dotenv_values(Path(__file__).with_name(".env"))

st.title("F1 Assistant")

if st.button("Who scored the most race points in 2021?"):
    query = """
        MATCH (:Season {year: $year})<-[:IN_SEASON]-(:Race)
              <-[:FOR_RACE]-(res:Result)-[:BY_DRIVER]->(d:Driver)
        RETURN d.forename + ' ' + d.surname AS Driver,
               sum(res.points) AS Points,
               sum(CASE WHEN res.position = 1 THEN 1 ELSE 0 END) AS Wins
        ORDER BY Points DESC, Wins DESC
        LIMIT 1
    """
    try:
        response = requests.post(
            config["NEO4J_QUERY_API_URL"],
            auth=(config["NEO4J_USERNAME"], config["NEO4J_PASSWORD"]),
            json={"statement": query, "parameters": {"year": 2021}},
            timeout=20,
        )
        response.raise_for_status()
        result = response.json()

        if result.get("errors"):
            st.error("Aura returned a query error.")
        else:
            data = result["data"]
            st.table(pd.DataFrame(data["values"], columns=data["fields"]))
    except requests.RequestException:
        st.error("Could not reach Aura. Check the instance and local connection settings.")