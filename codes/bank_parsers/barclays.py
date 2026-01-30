



def empty_particulars(df):
    df = df[df['particulars'].notna() & (df['particulars'].astype(str).str.strip() != '')]

    return df

def drop_deb_cred_bal(df):
    df = df.dropna(subset=['debit', 'credit', 'balance'], how='all')
    df = df.reset_index(drop=True)
    return df

def unsel_sel(df):
    df = df.apply(lambda col: col.astype(str).str.replace(':unselected:', '', regex=False).str.replace(':selected:', '', regex=False))
    return df




def postprocess_df(df):
    """
    Post-process the DataFrame.
    """

    df = empty_particulars(df)
    df = drop_deb_cred_bal(df)
    df = unsel_sel(df)
    
    return df