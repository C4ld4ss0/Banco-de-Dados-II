# Script 2/5: Gera dados_limpos/jogos_generos.csv
import csv
import json
import os

#Mesma coisa do Script 1
csv.field_size_limit(2**31 - 1)

pasta_script = os.path.dirname(os.path.abspath(__file__))
pasta_base = os.path.dirname(pasta_script)
arquivo_entrada = pasta_base + "/steam_game.csv"
pasta_saida = pasta_base + "/dados_limpos"
arquivo_saida = pasta_saida + "/jogos_generos.csv"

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

    if linha["genres"] != "":
        try:
            lista_generos = json.loads(linha["genres"])
            ja_foi = []
            for item in lista_generos:
                gid = str(item.get("id", "")).strip()
                desc = str(item.get("description", "")).strip()

                if gid != "" and desc != "":
                    if gid not in ja_foi:
                        ja_foi.append(gid)
                        pares.append([appid, gid])

                        if gid not in contagem_nomes:
                            contagem_nomes[gid] = {}
                        if desc not in contagem_nomes[gid]:
                            contagem_nomes[gid][desc] = 0
                        contagem_nomes[gid][desc] = contagem_nomes[gid][desc] + 1
        except:
            pass

arq_in.close()

# Descobre manualmente o nome mais frequente de cada ID
nome_padrao = {}
for gid in contagem_nomes:
    maior_qtd = -1
    melhor_nome = ""
    for desc in contagem_nomes[gid]:
        qtd = contagem_nomes[gid][desc]
        if qtd > maior_qtd:
            maior_qtd = qtd
            melhor_nome = desc
    nome_padrao[gid] = melhor_nome

arq_out = open(arquivo_saida, "w", encoding="utf-8", newline="")
escritor = csv.writer(arq_out)
escritor.writerow(["steam_appid", "genre_id", "genre"])

for par in pares:
    appid = par[0]
    gid = par[1]
    escritor.writerow([appid, gid, nome_padrao[gid]])

arq_out.close()

print("Gerado " + arquivo_saida + " com " + str(len(pares)) + " linhas.")