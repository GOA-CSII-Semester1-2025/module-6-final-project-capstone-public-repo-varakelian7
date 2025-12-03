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
        happiness_data[entity] = {"Happiness": float(score), "Poverty": -1, "Region": region}

file.close()

file = open("poverty_line.csv", "r")
for line in file:
    line = line.strip()
    line = line.split(",")
    (c_id, entity, i_id, ind, year, poverty) = line
    if entity != "Country_E" and entity in happiness_data and poverty != "" and float(poverty)!=0:
        happiness_data[entity]["Poverty"] = float(poverty)

file.close()

filtered_happiness_data = {}
for country in happiness_data:
    if happiness_data[country]["Poverty"] != -1:
        filtered_happiness_data[country] = happiness_data[country]

countries = list(filtered_happiness_data.keys())
poverty_vals = []
happiness_vals =[]
for country in countries:
    poverty_vals.append(filtered_happiness_data[country]["Poverty"])
    happiness_vals.append(filtered_happiness_data[country]["Happiness"])
x_positions = list(range(1, len(countries) + 1))
source = ColumnDataSource(data=dict(
    x=x_positions,
    countries=countries,
    poverty_vals=poverty_vals
))
f1 = figure(width=1000, x_range=(0, len(countries)+1),x_axis_label='', y_axis_label='% below $1.90/day')
f1.vbar(x="x",width=.95,top="poverty_vals",line_color="black",source=source)
hover = HoverTool(tooltips=[
        ("Country", "@countries"),
        ("Poverty", "@poverty_vals")
    ])
f1.add_tools(hover)

poverty_sorted = {}
length = len(filtered_happiness_data)
for i in range(length):
    current_highest = ""
    current_highest_val = -1
    for country in filtered_happiness_data:
        if filtered_happiness_data[country]["Poverty"] > current_highest_val:
            current_highest_val = happiness_data[country]["Poverty"]
            current_highest = country
    poverty_sorted[current_highest] = filtered_happiness_data[current_highest]
    filtered_happiness_data.pop(current_highest)

countries = list(poverty_sorted.keys())
poverty_vals = []
happiness_vals =[]
for country in countries:
    poverty_vals.append(poverty_sorted[country]["Poverty"])
    happiness_vals.append(poverty_sorted[country]["Happiness"])
x_positions = list(range(1, len(countries) + 1))
source = ColumnDataSource(data=dict(
    x=x_positions,
    countries=countries,
    poverty_vals=poverty_vals,
    happiness_vals=happiness_vals
))
f2 = figure(width=1000, x_range=(0, len(countries)+1), y_axis_label='Cantril ladder score', x_axis_label='')
f2.vbar(x="x",width=.95,top="happiness_vals",line_color="black",source=source)
hover = HoverTool(tooltips=[
        ("Country", "@countries"),
        ("Poverty", "@poverty_vals"),
        ("Happiness", "@happiness_vals")
    ])
f2.add_tools(hover)

f3 = figure(width=1000, y_axis_label='Cantril ladder score', x_axis_label='% below $1.90/day')
f3.scatter(x="poverty_vals", y="happiness_vals", size=8, line_color="black", source=source)
f3.add_tools(hover)
slope, intercept = np.polyfit(poverty_vals, happiness_vals, 1)
y_predicted = [slope * i + intercept for i in poverty_vals]
f3.line(poverty_vals, y_predicted, line_color = 'black')
r_squared = r2_score(happiness_vals, y_predicted)
print(r_squared)

a,b = np.polyfit(np.log(poverty_vals), happiness_vals, 1)
y_predicted_new = a * np.log(poverty_vals) + b
x3 = np.linspace(100, max(poverty_vals), 100) 
y3 = a*np.log(x3) + b
f3.line(x3, y3, line_color = 'black')
f3.line(poverty_vals, y_predicted_new, line_color = 'black')
r_squared_new = r2_score(happiness_vals, y_predicted_new)
print(r_squared_new)

f = gridplot([[f1], [f2], [f3]])
show(f)

