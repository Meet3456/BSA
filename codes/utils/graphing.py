import numpy as np
import os
import pandas as pd
from plotly.colors import n_colors
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio

import data_standardization.analyzer_v7 as analyzer_v7

def custom_legend_name(new_names, fig_name, fig_in_func=None):
    #Function to change legend names in plots
    if fig_in_func != None:
        for i, new_name in enumerate(new_names):
            if i < len(fig_in_func.data):
                fig_in_func.data[i].name = new_name
        return fig_in_func
    for i, new_name in enumerate(new_names):
        if i < len(fig_name.data):
            fig_name.data[i].name = new_name

def get_color_array(array):
    #Helper function for creating heatmaps in table graphs
    #Divides array into categories used for heatmap type colouring in table graphs
    amts = [2000, 10000, 50000, 100000]
    return [0 if abs(x)<=amts[0] else 1 if abs(x)<=amts[1] else 2 if abs(x)<=amts[2] 
            else 3 if abs(x)<=amts[3] else 4 for x in array]

def create_monthly_top5_tables(result_df):
    #Function for Monthly Top 5 Debits/Credits
    #Creates all (12 or less) table figures and returns them in a list
    table_figs = []
    gen_colors = n_colors('rgb(197,241,255)', 'rgb(1,113,150)', 5, colortype='rgb')
    for month in result_df.year_plus_month.unique():
        table_df = result_df[result_df.year_plus_month == month]
        fig_table = go.Figure(data=[go.Table(columnwidth = [25,200,50,20],
            header=dict(values=['Date','Particulars','Amount','Type'],
                        fill_color='#2A3E5F',
                        font = dict(color='white'),
                        align='center',
                        height=35),
            cells=dict(values=[table_df.Date, table_df.Particulars, table_df.Amount, table_df.Type],
                       align='left',
                       height=30,
                       fill_color = ['lavender'] + ['lavender'] + 
                                    [list(np.array(gen_colors)[get_color_array(x)]) for x in [(table_df.Amount)]] +
                                    ['lavender']))
                        ])
        
        fig_table.update_layout(height=450, width=1800, margin=dict(t=50,b=0,l=0), title_text = month, title_x=0,
                                title_y=0.95)
        table_figs.append(fig_table)
    return table_figs

def save_monthly_top5_tables(tables, req_id):
    table_count = 1
    height = 450
    graph_count = 0
    # empty_graph_count = 0
    for table in tables:
        table.write_image(f'graph_images_{req_id}/fig_monthly_top5_table_' + str(table_count) + '.svg', height=height)
        table_count += 1
        graph_count += 1
    # for x in range(8 - table_count):
    #     empty_fig = go.Figure(data=[go.Table()])
    #     empty_fig.write_image('graph_images/fig_monthly_top5_table_' + str(table_count) + '.svg', height=height)
    #     table_count += 1
    #     empty_graph_count += 1
    return graph_count

def create_and_save_figs_monthly_top5(df, req_id):

    #Trimming the dataframe to last six months or less
    
    start_date = (df.date.max() - pd.Timedelta(183, 'D')).strftime('%d-%m-%Y')
    end_date = df.date.max().strftime('%d-%m-%Y')
    df = analyzer_v7.trim_df_with_dates(df, start_date, end_date)

    #Creating a df (cred_df) that has top 5 credits for each month, year and a 'group' column used for merging with top 5 debits
    
    top5_cred_indices = df.groupby('g_month_plus_year')['credit'].nlargest(5).reset_index().level_1
    cred_df = df.loc[top5_cred_indices][['date','particulars','g_month_plus_year','credit']]
    cred_df['amount'] = cred_df['credit']
    cred_df.drop(['g_month_plus_year','credit'], axis=1, inplace=True)
    cred_df['type'] = 'Cr'

    #Creating a df (deb_df) that has top 5 debits for each month, year and a 'group' column used for merging with top 5 credits
    top5_deb_indices = df.groupby('g_month_plus_year')['debit'].nlargest(5).reset_index().level_1
    deb_df = df.loc[top5_deb_indices][['date','particulars','g_month_plus_year','debit']]
    deb_df['amount'] = deb_df['debit']
    deb_df.drop(['g_month_plus_year','debit'], axis=1, inplace=True)
    deb_df['type'] = 'Dr'

    #Merging deb_df and cred_df, changing column names to titlecase, 
    result_df = pd.concat([deb_df, cred_df])
    result_df['Year'] = result_df.date.dt.year
    result_df['Month'] = result_df.date.dt.month_name()
    result_df.columns = [x.title() for x in result_df.columns]
    result_df['year_plus_month'] = result_df['Year'].astype(str) + ' ' + result_df['Month']
    result_df = result_df.sort_values('Date')
    result_df.Date = result_df.Date.dt.strftime('%d %b %Y')
    tables = create_monthly_top5_tables(result_df)
    graph_count = save_monthly_top5_tables(tables, req_id)
    return graph_count
    
#Creating custom theme for plots
my_theme = go.layout.Template({
    'data': {'pie': [{'automargin': True, 'type': 'pie'}],
             'scatter': [{'marker': {'colorbar': {'outlinewidth': 0, 'ticks': ''}, 'size':12}, 'type': 'scatter',
                         'line':{'width':4}}],
             'table': [{'cells': {'line': {'color': 'white'}},
                        'header': {'line': {'color': 'white'}},
                        'type': 'table'}]},
    'layout': {'annotationdefaults': {'arrowcolor': '#2a3f5f', 'arrowhead': 0, 'arrowwidth': 1},
               'autotypenumbers': 'strict',
               'coloraxis': {'colorbar': {'outlinewidth': 0, 'ticks': ''}},
               'colorscale': {'diverging': [[0, '#8e0152'], [0.1, '#c51b7d'],
                                            [0.2, '#de77ae'], [0.3, '#f1b6da'],
                                            [0.4, '#fde0ef'], [0.5, '#f7f7f7'],
                                            [0.6, '#e6f5d0'], [0.7, '#b8e186'],
                                            [0.8, '#7fbc41'], [0.9, '#4d9221'], [1,
                                            '#276419']],
                              'sequential': [[0.0, '#0d0887'],
                                             [0.1111111111111111, '#46039f'],
                                             [0.2222222222222222, '#7201a8'],
                                             [0.3333333333333333, '#9c179e'],
                                             [0.4444444444444444, '#bd3786'],
                                             [0.5555555555555556, '#d8576b'],
                                             [0.6666666666666666, '#ed7953'],
                                             [0.7777777777777778, '#fb9f3a'],
                                             [0.8888888888888888, '#fdca26'], [1.0,
                                             '#f0f921']],
                              'sequentialminus': [[0.0, '#0d0887'],
                                                  [0.1111111111111111, '#46039f'],
                                                  [0.2222222222222222, '#7201a8'],
                                                  [0.3333333333333333, '#9c179e'],
                                                  [0.4444444444444444, '#bd3786'],
                                                  [0.5555555555555556, '#d8576b'],
                                                  [0.6666666666666666, '#ed7953'],
                                                  [0.7777777777777778, '#fb9f3a'],
                                                  [0.8888888888888888, '#fdca26'],
                                                  [1.0, '#f0f921']]},
               'colorway': ["#db2b39","#3d405b","#2fbf71","#faa613","#00a6fb"],
               'font': {'color': '#2a3f5f',
                        'size': 18},
               'legend': {'orientation': 'v',
                          'bordercolor': '#3D3D3D',
                          'borderwidth': 0.7,
                          'itemwidth': 30,
                          'x': 0.01,
                          'y': 1.075,
                          'title': None,
                          'bgcolor':'rgba(255,255,255,0.70)'},
               'margin': {'t':100, 'b':80},
               'paper_bgcolor': 'white',
               'plot_bgcolor': 'white',
               'shapedefaults': {'line': {'color': '#2a3f5f'}},
               'title': {'x': 0.5,
                        'font_size':30},
               'xaxis': {'automargin': True,
                         'gridcolor': '#eeeeee',
                         'linecolor': 'white',
                         'tickformat': '%b\n%Y',
                         'ticks': '',
                         'title': {'text':None, 'standoff': 0, 'font': {'color':'white'}},
                         'zerolinecolor': 'white',
                         'zerolinewidth': 2,
                         'hoverformat': '%d %b %Y'},
               'yaxis': {'automargin': True,
                         'gridcolor': '#eeeeee',
                         'linecolor': 'white',
                         'ticks': '',
                         'title': {'text':None, 'standoff': 0, 'font': {'color':'white'}},
                         'zerolinecolor': 'white',
                         'zerolinewidth': 2}}
})

pio.templates['my_theme'] = my_theme
pio.templates.default = 'my_theme'

def create_and_save_graphs(df, req_id):

    #Creating directory to store graph images in
    if not os.path.exists(f'graph_images_{req_id}'):
        os.makedirs(f'graph_images_{req_id}')

    #------------------------------------------------SCATTER PLOTS----------------------------------------------------------------

    # pio.templates['my_theme'].layout.plot_bgcolor = '#f8f9fa'


    #-----------------------------------------------------LINE PLOTS------------------------------------------------------------

    pio.templates['my_theme'].layout.plot_bgcolor = '#ffffff'

    #Balance Across Statement Period Plot

    fig_bal = px.line(x=df.date, y=df.balance)
    fig_bal.add_scatter(x=df.date, y=df.balance.rolling(window=7).mean(), line_dash='dot')
    fig_bal.update_layout(showlegend=False, xaxis_nticks=len(df.g_month_plus_year.unique()),)
    #                      title_text='Balance Across Statement Period<br><sup><span style="font-size:0.8em">(With Weekly Moving Average)</span></sup>')

    #---------------------------------------------------BAR PLOTS/HISTOGRAMS----------------------------------------------------

    #Monthly Average Balance Plot
    fig_mab = px.bar(df.groupby(['g_month_plus_year'], sort=False).mean()['balance'])
    fig_mab.update_layout(title_text='Monthly Average Balance', showlegend=False,
                        xaxis_nticks=len(df.g_month_plus_year.unique()))

    #Debit and Credit Value Plot
    df['deb_or_cred'] = df.apply(lambda x: 'deb' if pd.notnull(x['debit']) else 'cred', axis=1)
    fig_deb_cred = px.histogram(df, x=df.date, y=['debit','credit'], color='deb_or_cred', barmode='overlay',
                            nbins=len(df.g_month_plus_year.unique()), histfunc='sum')
    fig_deb_cred.update_layout(xaxis_nticks=len(df.g_month_plus_year.unique()), title_text='All Transactions Over Time',
                            legend = dict(title=None, orientation='h', borderwidth=0))
    legend_deb_cred = ['Debit','Credit'] if (df.deb_or_cred.iloc[0] == 'deb') else ['Credit', 'Debit']
    custom_legend_name(legend_deb_cred, fig_deb_cred)

    #Debit and Credit Count Plot
    fig_deb_cred_count = px.histogram(df, x=df.date, y=['debit','credit'], color='deb_or_cred',
                                    barmode='overlay',
                            nbins=len(df.g_month_plus_year.unique()), histfunc='count')
    fig_deb_cred_count.update_layout(xaxis_nticks=len(df.g_month_plus_year.unique()),
                                    title_text='Count Of All Transactions', legend = dict(title=None, orientation='h',
                                                                                        borderwidth=0))
    custom_legend_name(legend_deb_cred, fig_deb_cred_count)

    #-----------------------------------------------------PIE CHARTS-------------------------------------------------------------

    #Category By Size Debit and Credit Plot
    df_deb = df[df.debit.notna()]
    df_cred = df[df.credit.notna()]
    domains = [
        {'x': [0.0, 0.5], 'y': [0, 1]}, #left
        {'x': [0.5, 1], 'y': [0, 1]} #right
    ]
    fig_size_pie = go.Figure()
    fig_size_pie.add_pie(labels=df_deb.tran_size, values=df_deb.debit, domain=domains[0], textfont_size=30)
    fig_size_pie.add_pie(labels=df_cred.tran_size, values=df_cred.credit, domain=domains[1], textfont_size=30, rotation=180)
    fig_size_pie.update_layout(legend_xanchor='center', legend_x=0.5, legend_y=1.1)
    for pie in fig_size_pie.data:
        categorized_by_size = []
        for x in pie.labels:
            if x == 'Small':
                categorized_by_size.append("Small        <span style='font-size:1.3em'> </span>(< R2 000)")
            elif x == 'Medium':
                categorized_by_size.append("Medium      <span style='font-size:0.01em'> </span>(R2 000 - R10 000)")
            else:
                categorized_by_size.append("Large       <span style='font-size:1.2em'> </span> (> R10 000)")
        pie.labels = categorized_by_size
        pie.sort = False
    fig_size_pie.add_annotation(x=0.2,y=1.15, text='Debit Values', showarrow=False, font_size=26, borderwidth=0)
    fig_size_pie.add_annotation(x=0.8,y=1.15, text='Credit Values', showarrow=False, font_size=26, borderwidth=0)

    #Category By Size Debit Plot (For excel)
    fig_cat_size_deb = px.pie(df, values='debit', names='tran_size')
    fig_cat_size_deb.update_layout(legend_xanchor='left', title_text='Debit Values')
    fig_cat_size_deb.update_traces(textfont_size=30)

    #Category By Size Credit Plot (For excel)
    fig_cat_size_cred = px.pie(df, values='credit', names='tran_size')
    fig_cat_size_cred.update_layout(legend_xanchor='left', title_text='Credit Values')
    fig_cat_size_cred.update_traces(textfont_size=30)

    #Category By Mode Of Payment Debit Plot
    fig_cat_type_deb = px.pie(df, values='debit', names='category')
    fig_cat_type_deb.data[0].labels = ['Misc.' if x is None else x for x in fig_cat_type_deb.data[0].labels]
    fig_cat_type_deb.update_layout(legend_xanchor='left', title_text='Debit Values')
    fig_cat_type_deb.update_traces(textfont_size=30)

    #Category By Mode Of Payment Credit Plot
    fig_cat_type_cred = px.pie(df, values='credit', names='category')
    fig_cat_type_cred.data[0].labels = ['Misc.' if x is None else x for x in fig_cat_type_cred.data[0].labels]
    fig_cat_type_cred.update_layout(legend_xanchor='right', legend_x=0.99, title_text='Credit Values')
    fig_cat_type_cred.update_traces(textfont_size=30, rotation=180)

    #-----------------------------------------------------TABLES-------------------------------------------------------------

    
    #Top 5 Monthly Debits/Credits
    # create_and_save_figs_monthly_top5(df)
    

    #------------------------------------------------END OF PLOTS--------------------------------------------------------

    #Specifying default image saving options
    pio.kaleido.scope.default_format = 'svg'
    pio.kaleido.scope.default_width = 800 #max +100
    pio.kaleido.scope.default_height = 600 #max +100
    pio.kaleido.scope.default_scale = 1


    #Saving images inside a folder named 'graph_images' in current directory
    fig_bal.write_image(f'graph_images_{req_id}/fig_bal.svg', width=1800, height=800)
    fig_deb_cred.write_image(f'graph_images_{req_id}/fig_deb_cred.svg')
    fig_deb_cred_count.write_image(f'graph_images_{req_id}/fig_deb_cred_count.svg')
    fig_mab.write_image(f'graph_images_{req_id}/fig_mab.svg')
    fig_size_pie.write_image(f'graph_images_{req_id}/fig_size_pie.svg', width=1800, height=800)
    fig_cat_size_deb.write_image(f'graph_images_{req_id}/fig_cat_size_deb.svg', height=750)
    fig_cat_size_cred.write_image(f'graph_images_{req_id}/fig_cat_size_cred.svg', height=750)
    fig_cat_type_deb.write_image(f'graph_images_{req_id}/fig_cat_type_deb.svg', height=750)
    fig_cat_type_cred.write_image(f'graph_images_{req_id}/fig_cat_type_cred.svg', height=750)