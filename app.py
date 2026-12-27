import streamlit as st
import pandas as pd

st.title("Sales Insights App")

file = st.file_uploader("Upload your sales CSV", type="csv")

if file is not None:
    df = pd.read_csv(file)

    # clean the data
    df["item"] = df["item"].str.strip().str.title()
    df = df.dropna(subset=["date", "item", "quantity", "price"])
    df["total"] = df["quantity"] * df["price"]

    st.subheader("Your data")
    st.dataframe(df)

    st.metric("Total sales", df["total"].sum())

    st.subheader("Sales by item")
    st.bar_chart(df.groupby("item")["total"].sum())

    st.subheader("Daily sales")
    st.line_chart(df.groupby("date")["total"].sum())

    st.subheader("Quick insights")

    qty = df.groupby("item")["quantity"].sum()
    st.write("Best selling item:", qty.idxmax())
    st.write("Least selling item:", qty.idxmin())

    day_sales = df.groupby("date")["total"].sum()
    st.write("Best day:", day_sales.idxmax())

    if st.button("Explain my sales"):
        from crewai import Agent, Task, Crew, LLM

        llm = LLM(model="groq/openai/gpt-oss-120b",
                  api_key=st.secrets["GROQ_API_KEY"])

        summary = f"""Total sales: {df['total'].sum()}
Quantity sold by item: {qty.to_dict()}
Sales by date: {day_sales.to_dict()}"""

        analyst = Agent(role="Analyst", goal="Explain sales in easy words",
                        backstory="You help small shop owners.", llm=llm)
        advisor = Agent(role="Advisor", goal="Give practical suggestions",
                        backstory="You advise small shops.", llm=llm)

        task1 = Task(description="Explain these results: {summary}",
                     expected_output="3 short points", agent=analyst)
        task2 = Task(description="Suggest actions for these results: {summary}",
                     expected_output="The explanation and 2 suggestions",
                     agent=advisor, context=[task1])

        crew = Crew(agents=[analyst, advisor], tasks=[task1, task2])

        with st.spinner("Thinking..."):
            result = crew.kickoff(inputs={"summary": summary})
        st.write(result.raw)
