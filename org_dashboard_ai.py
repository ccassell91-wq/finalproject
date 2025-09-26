import streamlit as st
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt

# Load data from Excel file
file_path = "synthetic_org_100.xlsx"
employees = pd.read_excel(file_path, sheet_name="Employees", engine="openpyxl")
org_edges = pd.read_excel(file_path, sheet_name="OrgEdges", engine="openpyxl")

# Build org graph
G = nx.DiGraph()
for _, row in org_edges.iterrows():
    G.add_edge(row["ManagerID"], row["EmployeeID"])

# Compute span of control
span_of_control = employees["ManagerID"].value_counts()
flagged_managers = span_of_control[(span_of_control < 4) | (span_of_control > 12)]

# Compute org depth from head (assumed to be top-level manager with no manager)
head_id = employees[employees["ManagerID"].isna()]["EmployeeID"].values[0]
depths = {}
for node in nx.descendants(G, head_id):
    try:
        depths[node] = nx.shortest_path_length(G, source=head_id, target=node)
    except nx.NetworkXNoPath:
        depths[node] = None
deep_layer_employees = {k: v for k, v in depths.items() if v is not None and v > 6}

# Streamlit UI
st.title("📊 Organizational Dashboard with AI Insights")

# Sidebar filters
locations = st.sidebar.multiselect("📍 Filter by Location", options=employees["Location"].unique())
job_families = st.sidebar.multiselect("🧬 Filter by Job Family", options=employees["JobFamily"].unique())

filtered_employees = employees.copy()
if locations:
    filtered_employees = filtered_employees[filtered_employees["Location"].isin(locations)]
if job_families:
    filtered_employees = filtered_employees[filtered_employees["JobFamily"].isin(job_families)]

st.subheader("👥 Filtered Employee Table")
st.dataframe(filtered_employees)

# Span of control chart
st.subheader("⚠️ Span of Control Flags")
st.write("Managers with fewer than 4 or more than 12 direct reports:")
st.dataframe(employees[employees["EmployeeID"].isin(flagged_managers.index)])

# Org depth chart
st.subheader("🏔️ Deep Org Layers")
st.write("Employees more than 6 layers deep from the head of the org:")
st.dataframe(employees[employees["EmployeeID"].isin(deep_layer_employees.keys())])

# Org chart visualization
st.subheader("📈 Org Chart Visualization with Annotations")
plt.figure(figsize=(12, 8))
pos = nx.spring_layout(G, seed=42)
node_colors = []
labels = {}

for node in G.nodes():
    if node in flagged_managers:
        node_colors.append("red")
        labels[node] = f"{node}\nReports: {flagged_managers[node]}"
    elif node in deep_layer_employees:
        node_colors.append("purple")
        labels[node] = f"{node}\nDepth: {deep_layer_employees[node]}"
    else:
        node_colors.append("lightblue")
        labels[node] = node

nx.draw(G, pos, with_labels=True, labels=labels, node_color=node_colors, node_size=800, font_size=8)
st.pyplot(plt)

# Footer
st.markdown("---")
st.markdown("✅ AI insights include span of control flags and deep org layer detection.")
