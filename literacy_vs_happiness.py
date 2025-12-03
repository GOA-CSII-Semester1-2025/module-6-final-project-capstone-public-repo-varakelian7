from bokeh.plotting import figure, show
from bokeh.models import HoverTool,ColumnDataSource, Slope
from bokeh.layouts import gridplot
import numpy as np
from sklearn.metrics import r2_score



file = open("gdp_happiness.csv", "r")
happiness_data = {}
for line in file:
    line = line.strip()
    line = line.split(",")
    (entity,code,year,score,gdp,region) = line[:6]
    if entity != "Entity":
        happiness_data[entity] = {"Happiness": float(score), "Literacy": -1, "Region": region}

file.close()

file = open("literacy.csv", "r")
for line in file:
    line = line.strip()
    line = line.split(",")
    (entity,code,year,literacy,time) = line
    if entity != "Entity" and entity in happiness_data and literacy != "":
        happiness_data[entity]["Literacy"] = float(literacy)

file.close()

filtered_happiness_data = {}
for country in happiness_data:
    if happiness_data[country]["Literacy"] != -1:
        filtered_happiness_data[country] = happiness_data[country]

countries = list(filtered_happiness_data.keys())
literacy_vals = []
happiness_vals =[]
for country in countries:
    literacy_vals.append(filtered_happiness_data[country]["Literacy"])
    happiness_vals.append(filtered_happiness_data[country]["Happiness"])
x_positions = list(range(1, len(countries) + 1))
source = ColumnDataSource(data=dict(
    x=x_positions,
    countries=countries,
    literacy_vals=literacy_vals
))
f1 = figure(width=1000, x_range=(0, len(countries)+1), y_axis_label='Literacy rate (%)', x_axis_label='')
f1.vbar(x="x",width=.95,top="literacy_vals",line_color="black",source=source)
hover = HoverTool(tooltips=[
        ("Country", "@countries"),
        ("Literacy", "@literacy_vals")
    ])
f1.add_tools(hover)

literacy_sorted = {}
length = len(filtered_happiness_data)
for i in range(length):
    current_highest = ""
    current_highest_val = -1
    for country in filtered_happiness_data:
        if filtered_happiness_data[country]["Literacy"] > current_highest_val:
            current_highest_val = happiness_data[country]["Literacy"]
            current_highest = country
    literacy_sorted[current_highest] = filtered_happiness_data[current_highest]
    filtered_happiness_data.pop(current_highest)

countries = list(literacy_sorted.keys())
literacy_vals = []
happiness_vals =[]
for country in countries:
    literacy_vals.append(literacy_sorted[country]["Literacy"])
    happiness_vals.append(literacy_sorted[country]["Happiness"])
x_positions = list(range(1, len(countries) + 1))
source = ColumnDataSource(data=dict(
    x=x_positions,
    countries=countries,
    literacy_vals=literacy_vals,
    happiness_vals=happiness_vals
))
f2 = figure(width=1000, x_range=(0, len(countries)+1),y_axis_label='Cantril ladder score', x_axis_label='')
f2.vbar(x="x",width=.95,top="happiness_vals",line_color="black",source=source)
hover = HoverTool(tooltips=[
        ("Country", "@countries"),
        ("Literacy", "@literacy_vals"),
        ("Happiness", "@happiness_vals")
    ])
f2.add_tools(hover)

f3 = figure(width=1000, y_axis_label='Cantril ladder score', x_axis_label='Literacy rate (%)')
f3.scatter(x="literacy_vals", y="happiness_vals", size=8, line_color="black", source=source)
f3.add_tools(hover)
slope, intercept = np.polyfit(literacy_vals, happiness_vals, 1)
y_predicted = [slope * i + intercept for i in literacy_vals]
f3.line(literacy_vals, y_predicted, line_color = 'black')
r_squared = r2_score(happiness_vals, y_predicted)
print(r_squared)

f = gridplot([[f1], [f2], [f3]])
show(f)
