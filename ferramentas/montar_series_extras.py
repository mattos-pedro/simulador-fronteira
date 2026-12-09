"""Monta series_extras.xlsx (retornos diários) com dados públicos do repositório Dados-mercado.
Uso: python montar_series_extras.py <pasta_dados_mercado> <historico.xlsx da rodada> <saida.xlsx>

Coluna hedge = "sim": a série vai em dólar (sem câmbio) e o gerador aplica o mesmo carrego de hedge da classe Exterior."""
import sys
from pathlib import Path
import pandas as pd

CONFIG = {
    # nome da série: (tipo, código, segmento, hedge, fonte)
    "Inflação longa (IMA-B 5+)": ("ima", "IMA-B 5+", "Renda Fixa", "não", "ANBIMA, IMA-B 5+"),
    "Prefixado (IRF-M)": ("ima", "IRF-M", "Renda Fixa", "não", "ANBIMA, IRF-M"),
    "Crédito infraestrutura (IDA-IPCA Infra)": ("ida", "IDA - IPCA Infraestrutura", "Renda Fixa", "não", "ANBIMA, IDA-IPCA Infraestrutura"),
    "S&P 500 em R$": ("br", "IVVB11.SA", "Exterior", "não", "ETF IVVB11 (B3), cotação via Yahoo Finance"),
    "S&P 500 com hedge": ("usd_de_br", "IVVB11.SA", "Exterior", "sim", "IVVB11 ÷ PTAX (retorno em dólar) com o carrego de hedge da classe Exterior"),
    "Bolsas emergentes em R$": ("etf", "EEM", "Exterior", "não", "ETF EEM com dividendos (Yahoo Finance) × PTAX"),
    "Treasuries longas em R$": ("etf", "TLT", "Exterior", "não", "ETF TLT com dividendos (Yahoo Finance) × PTAX"),
    "Renda fixa EUA em R$ (sem hedge)": ("etf", "AGG", "Exterior", "não", "ETF AGG com dividendos (Yahoo Finance) × PTAX"),
    "Ouro em R$": ("usd", "GC=F", "Alternativos", "não", "Ouro, contrato futuro (Yahoo Finance) × PTAX"),
    "High yield EUA em R$": ("etf", "HYG", "Exterior", "não", "ETF HYG com dividendos (Yahoo Finance) × PTAX"),
    "Dívida emergente em US$ em R$": ("etf", "EMB", "Exterior", "não", "ETF EMB com dividendos (Yahoo Finance) × PTAX"),
}


def main(dm, hist, saida):
    dm = Path(dm)
    datas = pd.DatetimeIndex(pd.to_datetime(pd.read_excel(hist, sheet_name="retornos", usecols=["data"])["data"])).sort_values()
    ima = pd.read_csv(dm / "dados/anbima/ima_resumo.csv", usecols=["indice", "data", "numero_indice"], parse_dates=["data"])
    ida = pd.read_csv(dm / "dados/anbima/ida_resumo.csv", usecols=["indice", "data", "numero_indice"], parse_dates=["data"])
    g = pd.read_csv(dm / "dados/macro/mercados_globais.csv", parse_dates=["data"]).set_index("data").sort_index()
    dv = pd.read_csv(dm / "dados/macro/mercados_globais_dividendos.csv", parse_dates=["data"])
    sgs = pd.read_csv(dm / "dados/macro/bcb_sgs.csv", parse_dates=["data"])
    ptax = sgs[sgs.codigo == 1].set_index("data")["valor"].sort_index()

    def em_reais(p):   # preço em dólar → reais pela PTAX do mesmo dia (ou a última disponível)
        px = ptax.reindex(p.index.union(ptax.index)).ffill().reindex(p.index)
        return (p * px).dropna()

    def retorno_total(tk):   # índice de retorno total do ETF, em dólar: (P_t + D_t) / P_{t-1}
        p = g[tk].dropna()
        d = dv[dv.ticker == tk].groupby("data")["dividendo"].sum().reindex(p.index).fillna(0.0)
        r = (p + d) / p.shift(1) - 1
        return (1 + r.fillna(0)).cumprod()

    precos, classes = {}, []
    for nome, (tipo, cod, seg, hedge, fonte) in CONFIG.items():
        if tipo == "ima":
            p = ima[ima.indice == cod].set_index("data")["numero_indice"]
        elif tipo == "ida":
            p = ida[ida.indice == cod].set_index("data")["numero_indice"]
        elif tipo == "br":
            p = g[cod].dropna()
        elif tipo == "usd_de_br":
            p = g[cod].dropna(); px = ptax.reindex(p.index.union(ptax.index)).ffill().reindex(p.index); p = (p / px).dropna()
        elif tipo == "etf":
            p = em_reais(retorno_total(cod))
        elif tipo == "usd":
            p = em_reais(g[cod].dropna())
        precos[nome] = p
        classes.append((nome, nome, seg, fonte, hedge))
    ret = pd.DataFrame(index=datas)
    for k, p in precos.items():
        p = p.sort_index(); p = p[~p.index.duplicated(keep="last")]
        pp = p.reindex(p.index.union(datas)).ffill().reindex(datas)   # feriado lá fora repete o preço
        r = pp.pct_change(); r[r.index <= p.index.min()] = float("nan")
        ret[k] = r
    ret.index.name = "data"
    with pd.ExcelWriter(saida) as w:
        ret.reset_index().to_excel(w, sheet_name="retornos", index=False)
        pd.DataFrame(classes, columns=["serie", "nome", "segmento", "fonte", "hedge"]).to_excel(w, sheet_name="classes", index=False)
    print(ret.describe().T[["count", "mean", "std"]])


if __name__ == "__main__":
    main(*sys.argv[1:4])
