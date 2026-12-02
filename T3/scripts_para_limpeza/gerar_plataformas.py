# Script 5/5: Gera dados_limpos/jogos_plataformas.csv
import csv
import json
import os

#Mesma coisa do Script 1
csv.field_size_limit(2**31 - 1)

pasta_script = os.path.dirname(os.path.abspath(__file__))
pasta_base = os.path.dirname(pasta_script)
arquivo_entrada = pasta_base + "/steam_game.csv"
pasta_saida = pasta_base + "/dados_limpos"
arquivo_saida = pasta_saida + "/jogos_plataformas.csv"

if not os.path.exists(pasta_saida):
    os.makedirs(pasta_saida)

resultado = []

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

    if linha["platforms"] != "":
        try:
            pl = json.loads(linha["platforms"])
            if type(pl) == dict:
                if pl.get("windows") == True:
                    resultado.append([appid, "Windows"])
                if pl.get("mac") == True:
                    resultado.append([appid, "Mac"])
                if pl.get("linux") == True:
                    resultado.append([appid, "Linux"])
        except:
            pass

arq_in.close()

arq_out = open(arquivo_saida, "w", encoding="utf-8", newline="")
escritor = csv.writer(arq_out)
escritor.writerow(["steam_appid", "plataforma"])

for item in resultado:
    escritor.writerow(item)

arq_out.close()

print("Gerado " + arquivo_saida + " com " + str(len(resultado)) + " linhas.")