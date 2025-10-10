import marimo

__generated_with = "0.15.5"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import numpy as np
    return mo, pd


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""# **Lendo os dados do Google Sheets**""")
    return


@app.cell
def _(pd):
    def read_data(sheet_id):
        df = pd.read_csv(
            f'https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&sheet=All',
            parse_dates=['Carimbo de data/hora'],
            dayfirst='false'
        )

        return df
    return (read_data,)


@app.cell
def _(read_data):
    df1 = read_data('1Y9VohtcTmn9d7eJCvhVEuqfI7bQ125avFs-nOoIwtVg')
    df2 = read_data('1AWElfEKnMuuCzyCzjcewdJ1AJYRmWum7XNiOfLXQRf4')
    return df1, df2


@app.cell(hide_code=True)
def _(df1, df2, mo):
    mo.md(f"""As planilhas **não têm o mesmo número de colunas** (uma tem **{df1.shape[1]}**, a outra **{df2.shape[1]}**)""")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(
        r"""
    Para verificar a integridade dos dados, vou trabalhar em um **subconjunto de colunas** presente em ambas:

    - Data e hora do registro (**chave primária**);
    - Nome do educando;
    - CPF do educando;
    - Estado onde estudará;
    - Nome do alfabetizador.
    """
    )
    return


@app.cell
def _(df1, df2, pd):
    subset_df1 = pd.DataFrame({
        'DATA': df1['Carimbo de data/hora'],
        'EDUCANDO': df1['NOME COMPLETO'],
        'CPF': df1['CPF'],
        'ESTADO': df1['ESTADO ONDE ESTUDARÁ'],
        'ALFABETIZADOR': df1['NOME DO ALABETIZADOR ']
    })

    subset_df2 = pd.DataFrame({
        'DATA': df2['Carimbo de data/hora'],
        'EDUCANDO': df2['Nome Completo'],
        'CPF': df2['CPF*'],
        'ESTADO': df2['ESTADO ONDE ESTUDARÁ'],
        'ALFABETIZADOR': df2['NOME DO/A ALABETIZADOR/A ']
    })
    return subset_df1, subset_df2


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""# **Testes**""")
    return


@app.cell
def _(df1, df2):
    print(df1.columns)
    print(df2.columns)
    return


@app.cell
def _(df1, df2, pd):
    address1 = pd.DataFrame({
        'DATA': df1['Carimbo de data/hora'],
        'ALFABETIZADOR': df1['NOME DO ALABETIZADOR '],
        'ESTADO': df1['ESTADO ONDE ESTUDARÁ'],
        'LOCAL DA SALA': df1['LOCAL DA SALA DE AULA '],
        'CIDADE': df1['CIDADE'],
        'BAIRRO OU COMUNIDADE': df1['BAIRRO E Comunidade']
    })

    address2 = pd.DataFrame({
        'DATA': df2['Carimbo de data/hora'],
        'ALFABETIZADOR': df2['NOME DO/A ALABETIZADOR/A '],
        'ESTADO': df2['ESTADO ONDE ESTUDARÁ'],
        'LOCAL DA SALA': df2['LOCAL DA SALA DE AULA '],
        'CIDADE': df2['CIDADE'],
        'BAIRRO OU COMUNIDADE': df2['BAIRRO E Comunidade']
    })

    address = pd.concat([address1, address2], ignore_index=True).sort_values(by='DATA').reset_index(drop=True)
    return (address,)


@app.cell
def _(address):
    colunas = address.select_dtypes(include=['object']).columns

    for c in colunas:
        address[c] = address[c].str.split().str.join(' ')

    add_upper = address.map(lambda x: x.upper() if isinstance(x, str) else x)

    add_final = add_upper.drop_duplicates(subset=['ALFABETIZADOR'], keep='first').reset_index(drop=True)
    add_final2 = add_final.drop_duplicates(subset=['LOCAL DA SALA'], keep='first').reset_index(drop=True)
    return (add_final2,)


@app.cell
def _(add_final2):
    add_pe = add_final2[add_final2['ESTADO'] == 'PERNAMBUCO']
    add_pe
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""# **Concatenando as planilhas**""")
    return


@app.cell
def _(pd, subset_df1, subset_df2):
    df_raw = pd.concat([subset_df1, subset_df2], ignore_index=True).sort_values(by='DATA').reset_index(drop=True)
    return (df_raw,)


@app.cell(hide_code=True)
def _(df_raw, mo):
    mo.md(f"""As duas planilhas têm, juntas, **{df_raw.shape[0]} registros**.""")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""# **Limpando os dados**""")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""Primeiro, vou **eliminar os espaços em branco** no início, no fim e duplicados entre valores de texto.""")
    return


@app.cell
def _(df_raw):
    str_cols = df_raw.select_dtypes(include=['object']).columns

    for col in str_cols:
        df_raw[col] = df_raw[col].str.split().str.join(' ')
    return (str_cols,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""Para **melhorar a legibilidade** e **facilitar a agregação**, vou converter todos os valores de texto para **caixa alta**.""")
    return


@app.cell
def _(df_raw):
    df_trim = df_raw.map(lambda x: x.upper() if isinstance(x, str) else x)
    return (df_trim,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""**Elimina números**, **caracteres especiais** e **diacríticos** das colunas `EDUCANDO` e `ALFABETIZADOR`.""")
    return


@app.cell
def _(df_trim, str_cols):
    colunas_para_limpar = ['EDUCANDO', 'ALFABETIZADOR']

    for coluna in colunas_para_limpar:
        cl1 = df_trim[coluna].str.replace(r'[^\w\s]', ' ', regex=True)
        cl2 = cl1.str.replace(r'\d+', '', regex=True)
        cl3 = cl2.str.replace(r'\s+', ' ', regex=True).str.strip()

        clf = cl3.str.normalize('NFKD').str.encode('ascii', errors='ignore').str.decode('utf-8')

        df_trim[coluna] = clf

    for coluna in str_cols:
        df_trim[coluna] = df_trim[coluna].str.split().str.join(' ')
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""Elimina **caracteres não numéricos** da coluna `CPF`.""")
    return


@app.cell
def _(df_trim):
    df_trim['CPF'] = df_trim['CPF'].str.replace(r'\D', '', regex=True)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""**CPFs** com menos de 11 dígitos são prenchidos com zeros à esquerda.""")
    return


@app.cell
def _(df_trim):
    df_trim['CPF'] = df_trim['CPF'].str.zfill(11)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""# **Validando o CPF**""")
    return


@app.function
def valida_cpf(cpf):
    """
    Função para validar um CPF.
    Retorna o CPF, se for válido, e 'CPF INVÁLIDO' caso contrário.
    """
    # Garante que o CPF é uma string
    cpf = str(cpf)

    # 1. Verifica se o CPF tem 11 dígitos e se são todos numéricos
    if not cpf.isdigit() or len(cpf) != 11:
        return 'CPF INVÁLIDO'

    # 2. Verifica se todos os dígitos são iguais (ex: 111.111.111-11), o que é inválido
    if len(set(cpf)) == 1:
        return 'CPF INVÁLIDO'

    # 3. Validação dos dígitos verificadores
    try:
        # Cálculo do primeiro dígito verificador
        soma = 0
        for i in range(9):
            soma += int(cpf[i]) * (10 - i)
        resto = (soma * 10) % 11
        if resto == 10:
            resto = 0
        if resto != int(cpf[9]):
            return 'CPF INVÁLIDO'

        # Cálculo do segundo dígito verificador
        soma = 0
        for i in range(10):
            soma += int(cpf[i]) * (11 - i)
        resto = (soma * 10) % 11
        if resto == 10:
            resto = 0
        if resto != int(cpf[10]):
            return 'CPF INVÁLIDO'

    except ValueError:
        return 'CPF INVÁLIDO'

    # Se passou por todas as verificações, o CPF é válido
    return cpf


@app.cell
def _(df_trim):
    df_trim['CPF'] = df_trim['CPF'].apply(valida_cpf)
    return


@app.cell
def _(df_trim):
    df_validos = df_trim[df_trim['CPF'] != 'CPF INVÁLIDO']
    return (df_validos,)


@app.cell
def _(df_trim):
    df_invalidos = df_trim[df_trim['CPF'] == 'CPF INVÁLIDO']
    return (df_invalidos,)


@app.cell(hide_code=True)
def _(df_trim, df_validos, mo):
    mo.md(f"""Temos **{df_validos.shape[0]} CPFs válidos** ({(df_validos.shape[0] / df_trim.shape[0])*100:.2f}%).""")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""# **Duplicidade de CPF**""")
    return


@app.cell(hide_code=True)
def _(df_validos, mo):
    mo.md(f"""Dentre os registros com CPF válido, temos **{df_validos['CPF'].duplicated().sum()}** ocorrências de duplicidade.""")
    return


@app.cell
def _(df_validos):
    df_unicos = df_validos.drop_duplicates(subset=['CPF'], keep='first').reset_index(drop=True)
    return (df_unicos,)


@app.cell
def _(df_unicos):
    df_unicos
    return


@app.cell
def _(df_invalidos):
    df_invalidos_unicos = df_invalidos.drop_duplicates(subset=['EDUCANDO'], keep='first').reset_index(drop=True)
    return (df_invalidos_unicos,)


@app.cell
def _(df_invalidos_unicos):
    df_invalidos_unicos
    return


if __name__ == "__main__":
    app.run()
