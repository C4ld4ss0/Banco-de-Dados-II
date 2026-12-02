# Script 1/5: Gera dados_limpos/jogos.csv
import csv
import json
import os

#Não tava rodando toda a limpeza, gpt falou que isso aumenta o limite de tamanho do campo do csv, então coloquei
csv.field_size_limit(2**31 - 1)

pasta_script = os.path.dirname(os.path.abspath(__file__))
pasta_base = os.path.dirname(pasta_script)
arquivo_entrada = pasta_base + "/steam_game.csv"
pasta_saida = pasta_base + "/dados_limpos"
arquivo_saida = pasta_saida + "/jogos.csv"

if not os.path.exists(pasta_saida):
    os.makedirs(pasta_saida)

linhas_finais = []

arq_in = open(arquivo_entrada, "r", encoding="utf-8", errors="replace", newline="")
leitor = csv.DictReader(arq_in)

for linha in leitor:
    appid = linha["steam_appid"].strip()
    if appid == "":
        continue

    # Verifica se ainda nao lancou
    dados_data = {}
    if linha["release_date"] != "":
        try:
            dados_data = json.loads(linha["release_date"])
        except:
            dados_data = {}

    if dados_data.get("coming_soon") == True:
        continue

    # Quebra manual da data de lancamento (sem regex)
    texto_data = str(dados_data.get("date", ""))
    ano = ""
    mes = ""
    nome_mes = ""

    if texto_data != "":
        texto_limpo = texto_data.lower()
        texto_limpo = texto_limpo.replace(",", " ")
        texto_limpo = texto_limpo.replace(".", " ")
        texto_limpo = texto_limpo.replace("-", " ")
        texto_limpo = texto_limpo.replace("/", " ")
        partes = texto_limpo.split()

        for p in partes:
            if ano == "" and len(p) == 4 and p.isdigit():
                num_ano = int(p)
                if num_ano >= 1900 and num_ano <= 2099:
                    ano = num_ano

            if mes == "":
                if p == "jan" or p == "january" or p == "ene" or p == "enero" or p == "janeiro":
                    mes = 1
                    nome_mes = "Janeiro"
                elif p == "feb" or p == "february" or p == "fev" or p == "febrero" or p == "fevereiro":
                    mes = 2
                    nome_mes = "Fevereiro"
                elif p == "mar" or p == "march" or p == "marzo" or p == "março":
                    mes = 3
                    nome_mes = "Março"
                elif p == "apr" or p == "april" or p == "abr" or p == "abril":
                    mes = 4
                    nome_mes = "Abril"
                elif p == "may" or p == "mai" or p == "mayo" or p == "maio":
                    mes = 5
                    nome_mes = "Maio"
                elif p == "jun" or p == "june" or p == "junio" or p == "junho":
                    mes = 6
                    nome_mes = "Junho"
                elif p == "jul" or p == "july" or p == "julio" or p == "julho":
                    mes = 7
                    nome_mes = "Julho"
                elif p == "aug" or p == "august" or p == "ago" or p == "agosto":
                    mes = 8
                    nome_mes = "Agosto"
                elif p == "sep" or p == "sept" or p == "september" or p == "set" or p == "septiembre" or p == "setembro":
                    mes = 9
                    nome_mes = "Setembro"
                elif p == "oct" or p == "october" or p == "out" or p == "octubre" or p == "outubro":
                    mes = 10
                    nome_mes = "Outubro"
                elif p == "nov" or p == "november" or p == "noviembre" or p == "novembro":
                    mes = 11
                    nome_mes = "Novembro"
                elif p == "dec" or p == "december" or p == "dez" or p == "diciembre" or p == "dezembro":
                    mes = 12
                    nome_mes = "Dezembro"

    # Modelo de preco
    if linha["is_free"].strip().lower() == "true":
        modelo_preco = "Gratuito"
    else:
        modelo_preco = "Pago"

    # Faixa etaria (tenta DEJUS primeiro, depois required_age)
    faixa_etaria = ""
    if linha["ratings"] != "":
        try:
            obj_ratings = json.loads(linha["ratings"])
            if type(obj_ratings) == dict:
                dejus = obj_ratings.get("dejus")
                if type(dejus) == dict:
                    nota_dejus = str(dejus.get("rating", "")).strip().lower()
                    if nota_dejus == "l" or nota_dejus == "livre" or nota_dejus == "0":
                        faixa_etaria = "Livre"
                    elif nota_dejus == "10" or nota_dejus == "12" or nota_dejus == "14" or nota_dejus == "16" or nota_dejus == "18":
                        faixa_etaria = nota_dejus + "+"
        except:
            pass

    if faixa_etaria == "":
        idade_str = linha["required_age"].strip()
        try:
            if idade_str == "":
                idade = 0
            else:
                idade = int(idade_str)
        except:
            idade = 0

        if idade > 0:
            if idade <= 10:
                faixa_etaria = "10+"
            elif idade <= 12:
                faixa_etaria = "12+"
            elif idade <= 14:
                faixa_etaria = "14+"
            elif idade <= 16:
                faixa_etaria = "16+"
            else:
                faixa_etaria = "18+"
        else:
            faixa_etaria = "Sem classificação"

    # Precos e desconto
    moeda = ""
    preco_inicial = ""
    preco_final = ""
    desconto = ""

    if linha["price_overview"] != "":
        try:
            po = json.loads(linha["price_overview"])
            if type(po) == dict:
                moeda = po.get("currency", "")
                if po.get("initial") != None:
                    preco_inicial = "%.2f" % (po["initial"] / 100)
                if po.get("final") != None:
                    preco_final = "%.2f" % (po["final"] / 100)
                if po.get("discount_percent") != None:
                    desconto = po["discount_percent"]
        except:
            pass

    # Metacritic
    nota_metacritic = ""
    if linha["metacritic"] != "":
        try:
            mc = json.loads(linha["metacritic"])
            if type(mc) == dict:
                if mc.get("score") != None:
                    nota_metacritic = mc["score"]
        except:
            pass

    req_age_final = linha["required_age"].strip()
    if req_age_final == "":
        req_age_final = "0"

    linhas_finais.append([
        appid, modelo_preco, req_age_final, faixa_etaria,
        ano, mes, nome_mes, moeda, preco_inicial, preco_final,
        desconto, nota_metacritic
    ])

arq_in.close()

arq_out = open(arquivo_saida, "w", encoding="utf-8", newline="")
escritor = csv.writer(arq_out)
escritor.writerow([
    "steam_appid", "modelo_preco", "required_age", "faixa_etaria",
    "release_year", "release_month", "release_month_name",
    "price_currency", "price_initial", "price_final",
    "discount_percent", "metacritic_score"
])

for item in linhas_finais:
    escritor.writerow(item)

arq_out.close()

print("Gerado " + arquivo_saida + " com " + str(len(linhas_finais)) + " jogos.")