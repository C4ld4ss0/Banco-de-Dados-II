# Script 3/5: Gera dados_limpos/jogos_categorias.csv
import csv
import json
import os

#Mesma coisa do Script 1
csv.field_size_limit(2**31 - 1)

pasta_script = os.path.dirname(os.path.abspath(__file__))
pasta_base = os.path.dirname(pasta_script)
arquivo_entrada = pasta_base + "/steam_game.csv"
pasta_saida = pasta_base + "/dados_limpos"
arquivo_saida = pasta_saida + "/jogos_categorias.csv"

if not os.path.exists(pasta_saida):
    os.makedirs(pasta_saida)

pares = []
contagem_nomes = {}

arq_in = open(arquivo_entrada, "r", encoding="utf-8", errors="replace", newline="")
leitor = csv.DictReader(arq_in)

for linha in leitor:
    appid = linha["steam_appid"].strip()
    if appid == "":
        continue

    if linha["release_date"] != "":
        try:
            rd = json.loads(linha["release_date"])
            if rd.get("coming_soon") == True:
                continue
        except:
            pass

    if linha["categories"] != "":
        try:
            lista_cats = json.loads(linha["categories"])
            ja_foi = []
            for item in lista_cats:
                cid = str(item.get("id", "")).strip()
                desc = str(item.get("description", "")).strip()

                if cid != "" and desc != "":
                    if cid not in ja_foi:
                        ja_foi.append(cid)
                        pares.append([appid, cid])

                        if cid not in contagem_nomes:
                            contagem_nomes[cid] = {}
                        if desc not in contagem_nomes[cid]:
                            contagem_nomes[cid][desc] = 0
                        contagem_nomes[cid][desc] = contagem_nomes[cid][desc] + 1
        except:
            pass

arq_in.close()

# Descobre manualmente o nome mais frequente de cada ID
nome_padrao = {}
for cid in contagem_nomes:
    maior_qtd = -1
    melhor_nome = ""
    for desc in contagem_nomes[cid]:
        qtd = contagem_nomes[cid][desc]
        if qtd > maior_qtd:
            maior_qtd = qtd
            melhor_nome = desc
    nome_padrao[cid] = melhor_nome

arq_out = open(arquivo_saida, "w", encoding="utf-8", newline="")
escritor = csv.writer(arq_out)
escritor.writerow(["steam_appid", "category_id", "category"])

for par in pares:
    appid = par[0]
    cid = par[1]
    escritor.writerow([appid, cid, nome_padrao[cid]])

arq_out.close()

print("Gerado " + arquivo_saida + " com " + str(len(pares)) + " linhas.")