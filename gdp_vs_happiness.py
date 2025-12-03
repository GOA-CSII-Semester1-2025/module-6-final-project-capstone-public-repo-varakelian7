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
        happiness_data[entity] = {"Happiness": float(score), "GDP": float(gdp), "Region": region}

file.close()


countries = list(happiness_data.keys())
gdp_vals = []
happiness_vals =[]
for country in countries:
    gdp_vals.append(happiness_data[country]["GDP"])
    happiness_vals.append(happiness_data[country]["Happiness"])
x_positions = list(range(1, len(countries) + 1))
source = ColumnDataSource(data=dict(
    x=x_positions,
    countries=countries,
    gdp_vals=gdp_vals
))
f1 = figure(width=1000, x_range=(0, len(countries)+1), y_axis_label='GDP per capita, PPP (constant 2021 international $)', x_axis_label='')
f1.vbar(x="x",width=.95,top="gdp_vals",line_color="black",source=source)
hover = HoverTool(tooltips=[
        ("Country", "@countries"),
        ("GDP", "@gdp_vals")
    ])
f1.add_tools(hover)

gdp_sorted = {}
length = len(happiness_data)
for i in range(length):
    current_highest = ""
    current_highest_val = -1
    for country in happiness_data:
        if happiness_data[country]["GDP"] > current_highest_val:
            current_highest_val = happiness_data[country]["GDP"]
            current_highest = country
    gdp_sorted[current_highest] = happiness_data[current_highest]
    happiness_data.pop(current_highest)


countries = list(gdp_sorted.keys())
gdp_vals = []
happiness_vals =[]
for country in countries:
    gdp_vals.append(gdp_sorted[country]["GDP"])
    happiness_vals.append(gdp_sorted[country]["Happiness"])
x_positions = list(range(1, len(countries) + 1))
source = ColumnDataSource(data=dict(
    x=x_positions,
    countries=countries,
    gdp_vals=gdp_vals,
    happiness_vals=happiness_vals
))
f2 = figure(width=1000, x_range=(0, len(countries)+1), x_axis_label='', y_axis_label='Cantril ladder score')
f2.vbar(x="x",width=.95,top="happiness_vals",line_color="black",source=source)
hover = HoverTool(tooltips=[
        ("Country", "@countries"),
        ("GDP", "@gdp_vals"),
        ("Happiness", "@happiness_vals")
    ])
f2.add_tools(hover)
f3 = figure(width=1000, x_axis_label='GDP per capita, PPP (constant 2021 international $)', y_axis_label='Cantril ladder score')
f3.scatter(x="gdp_vals", y="happiness_vals", size=8, line_color="black", source=source)
f3.add_tools(hover)

slope, intercept = np.polyfit(gdp_vals, happiness_vals, 1)
y_predicted = [slope * i + intercept for i in gdp_vals]
f3.line(gdp_vals, y_predicted, line_color = 'black')
r_squared = r2_score(happiness_vals, y_predicted)
print(r_squared)

a,b = np.polyfit(np.log(gdp_vals), happiness_vals, 1)
y_predicted_new = a * np.log(gdp_vals) + b
x3 = np.linspace(100, max(gdp_vals), 100) 
y3 = a*np.log(x3) + b
f3.line(x3, y3, line_color = 'black')
f3.line(gdp_vals, y_predicted_new, line_color = 'black')
r_squared_new = r2_score(happiness_vals, y_predicted_new)
print(r_squared_new)

f = gridplot([[f1], [f2], [f3]])
show(f)
