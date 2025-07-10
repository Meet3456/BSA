import utils.common_functions as common_functions

def get_metrics_for_pie(df):
    #For piecharts, VALUES
    metrics_pie_value_html = {}

    pie_values1 = df.groupby('tran_size', sort=True).sum().debit.sort_values(ascending=False)
    pie_values2 = df.groupby('tran_size', sort=True).sum().credit.sort_values(ascending=False)
    pie_values3 = df.groupby('category', sort=True).sum().debit.sort_values(ascending=False)
    pie_values4 = df.groupby('category', sort=True).sum().credit.sort_values(ascending=False)


    # total_debits = summary_metrics_var['overall_debits'].strip(': ')
    # total_credits = summary_metrics_var['overall_credits'].strip(': ')
    metrics_pie_value_html['html_vpie11'] = pie_values1.index[0]
    metrics_pie_value_html['html_vpie12'] = common_functions.to_INR(pie_values1.values[0])
    metrics_pie_value_html['html_vpie13'] = pie_values1.index[1]
    metrics_pie_value_html['html_vpie14'] = common_functions.to_INR(pie_values1.values[1])
    metrics_pie_value_html['html_vpie21'] = pie_values2.index[0]
    metrics_pie_value_html['html_vpie22'] = common_functions.to_INR(pie_values2.values[0])
    metrics_pie_value_html['html_vpie23'] = pie_values2.index[1]
    metrics_pie_value_html['html_vpie24'] = common_functions.to_INR(pie_values2.values[1])
    try:
        metrics_pie_value_html['html_vpie31'] = pie_values3.index[0]
    except:
        metrics_pie_value_html['html_vpie31'] = ''
    try:
        metrics_pie_value_html['html_vpie32'] = common_functions.to_INR(pie_values3.values[0])
    except:
        metrics_pie_value_html['html_vpie32'] = ''
    try:
        metrics_pie_value_html['html_vpie33'] = pie_values3.index[1]
    except:
        metrics_pie_value_html['html_vpie33'] = ''
    try:
        metrics_pie_value_html['html_vpie34'] = common_functions.to_INR(pie_values3.values[1])
    except:
        metrics_pie_value_html['html_vpie34'] = ''
    try:
        metrics_pie_value_html['html_vpie41'] = pie_values4.index[0]
    except:
        metrics_pie_value_html['html_vpie41'] = ''
    try:
        metrics_pie_value_html['html_vpie42'] = common_functions.to_INR(pie_values4.values[0])
    except:
        metrics_pie_value_html['html_vpie42'] = ''
    try:
        metrics_pie_value_html['html_vpie43'] = pie_values4.index[1]
    except:
        metrics_pie_value_html['html_vpie43'] = ''
    try:
        metrics_pie_value_html['html_vpie44'] = common_functions.to_INR(pie_values4.values[1])
    except:
        metrics_pie_value_html['html_vpie44'] = ''

    #For piecharts, COUNTS
    metrics_pie_count_html = {}

    df_deb = df[df.debit.notna()]
    df_cred = df[df.credit.notna()]
    metrics_pie_count_html['html_deb_count'] = df_deb.shape[0]
    metrics_pie_count_html['html_cred_count'] = df_cred.shape[0]
    metrics_pie_count_html['html_cpie11'] = df_deb.tran_size.value_counts().index[0]
    metrics_pie_count_html['html_cpie12'] = df_deb.tran_size.value_counts().values[0]
    metrics_pie_count_html['html_cpie13'] = df_deb.tran_size.value_counts().index[1]
    metrics_pie_count_html['html_cpie14'] = df_deb.tran_size.value_counts().values[1]
    metrics_pie_count_html['html_cpie21'] = df_cred.tran_size.value_counts().index[0]
    metrics_pie_count_html['html_cpie22'] = df_cred.tran_size.value_counts().values[0]
    metrics_pie_count_html['html_cpie23'] = df_cred.tran_size.value_counts().index[1]
    metrics_pie_count_html['html_cpie24'] = df_cred.tran_size.value_counts().values[1]
    try:
        metrics_pie_count_html['html_cpie31'] = df_deb.category.value_counts().index[0]
    except:
        metrics_pie_count_html['html_cpie31'] = ''
    try:
        metrics_pie_count_html['html_cpie32'] = df_deb.category.value_counts().values[0]
    except:
        metrics_pie_count_html['html_cpie32'] = ''
    try:
        metrics_pie_count_html['html_cpie33'] = df_deb.category.value_counts().index[1]
    except:
        metrics_pie_count_html['html_cpie33'] = ''
    try:
        metrics_pie_count_html['html_cpie34'] = df_deb.category.value_counts().values[1]
    except:
        metrics_pie_count_html['html_cpie34'] = ''
    try:
        metrics_pie_count_html['html_cpie41'] = df_cred.category.value_counts().index[0]
    except:
        metrics_pie_count_html['html_cpie41'] = ''
    try:
        metrics_pie_count_html['html_cpie42'] = df_cred.category.value_counts().values[0]
    except:
        metrics_pie_count_html['html_cpie42'] = ''
    try:
        metrics_pie_count_html['html_cpie43'] = df_cred.category.value_counts().index[1]
    except:
        metrics_pie_count_html['html_cpie43'] = ''
    try:
        metrics_pie_count_html['html_cpie44'] = df_cred.category.value_counts().values[1]
    except:
        metrics_pie_count_html['html_cpie44'] = ''


    return metrics_pie_value_html, metrics_pie_count_html