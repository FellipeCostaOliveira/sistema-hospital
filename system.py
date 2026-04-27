import oracledb
import pandas as pd
from datetime import datetime
import json
import os

# Lista que armazena os usuários cadastrados
usuarios = []
# Lista que guarda todas as consultas
consultas = []
# Lista de especialidades médicas disponiveis
especialidades = ["Clínico Geral", "Cardiologia", "Dermatologia", "Ortopedia", "Pediatria", "Psicologia"]
# Dicionario que relaciona cada especialidade com seus médicos
medicos = {
    "Clínico Geral": ["Dr. Carlos Silva", "Dra. Maria Oliveira"],
    "Cardiologia": ["Dr. Roberto Almeida", "Dra. Juliana Santos"],
    "Dermatologia": ["Dra. Patrícia Lima", "Dr. Marcos Souza"],
    "Ortopedia": ["Dr. Fernando Costa", "Dra. Camila Pereira"],
    "Pediatria": ["Dra. Ana Rodrigues", "Dr. Paulo Mendes"],
    "Psicologia": ["Dra. Luciana Ferreira", "Dr. Ricardo Nunes"]
}
# Lista de horários padrão disponíveis para consultas
horarios_disponiveis = ["08:00", "09:00", "10:00", "11:00", "14:00", "15:00", "16:00", "17:00"]

usuario_logado = None



# Função para simular a limpeza da tela
def limpar_tela():
    os.system('cls' or 'clear')

# Função para validar CPF 
def validar_cpf(cpf):
    if len(cpf) != 11:
        return False
    for digito in cpf:
        if not digito.isdigit():
            return False
    return True

# Função para validar telefone 
def validar_telefone(telefone):
    if len(telefone) < 10 or len(telefone) > 11:
        return False
    for digito in telefone:
        if not digito.isdigit():
            return False
    return True

# Função para validar formato e validade de uma data 
def validar_data(data):
    if len(data) != 10:
        return False
    
    try:
        dia, mes, ano = data.split("/")
        dia = int(dia)
        mes = int(mes)
        ano = int(ano)
        
        if dia < 1 or dia > 31:
            return False
        if mes < 1 or mes > 12:
            return False
        if ano < 2025:
            return False
            
        if mes in [4, 6, 9, 11] and dia > 30:
            return False
        if mes == 2:
            if (ano % 4 == 0 and ano % 100 != 0) or (ano % 400 == 0):
                if dia > 29:
                    return False
            elif dia > 28:
                return False
                
        return True
    except:
        return False



# Função para cadastrar um novo usuário 
def cadastrar_usuario():
    limpar_tela()
    print("===== CADASTRO DE NOVO USUÁRIO =====")
    
    nome = input("Nome completo: ")
    while len(nome) < 5:
        print("Nome muito curto. Digite um nome válido.")
        nome = input("Nome completo: ")
    
    cpf = input("CPF (apenas números): ")
    while not validar_cpf(cpf):
        print("CPF inválido. Digite apenas 11 números.")
        cpf = input("CPF (apenas números): ")
    
    for usuario in usuarios:
        if usuario["cpf"] == cpf:
            print("CPF já cadastrado no sistema.")
            input("Pressione ENTER para voltar ao menu inicial...")
            return
    
    telefone = input("Telefone (apenas números com DDD): ")
    while not validar_telefone(telefone):
        print("Telefone inválido. Digite apenas números (10 ou 11 dígitos com DDD).")
        telefone = input("Telefone (apenas números com DDD): ")
    
    senha = input("Senha: ")
    while len(senha) < 4:
        print("Senha muito curta. Digite uma senha com pelo menos 4 caracteres.")
        senha = input("Senha: ")
    
    confirmacao = input("Confirme a senha: ")
    while senha != confirmacao:
        print("As senhas não coincidem. Tente novamente.")
        confirmacao = input("Confirme a senha: ")
    
    novo_usuario = {
        "nome": nome,
        "cpf": cpf,
        "telefone": telefone,
        "senha": senha
    }
    
    usuarios.append(novo_usuario)
    print("\nUsuário cadastrado com sucesso!")
    input("Pressione ENTER para continuar...")
    return True

# Função para login de usuário
def login():
    limpar_tela()
    print("===== LOGIN =====")
    
    cpf = input("CPF: ")
    senha = input("Senha: ")
    
    for usuario in usuarios:
        if usuario["cpf"] == cpf and usuario["senha"] == senha:
            global usuario_logado
            usuario_logado = usuario
            print(f'\nBem-vindo(a), {usuario["nome"]}!')
            input("Pressione ENTER para continuar...")
            return True
    
    print("\nCPF ou senha incorretos.")
    input("Pressione ENTER para voltar...")
    return False

# Função para marcar uma nova consulta
def marcar_consulta():
    limpar_tela()
    print("===== MARCAR CONSULTA =====")
    
    print("\nEspecialidades disponíveis:")
    for i, especialidade in enumerate(especialidades, 1):
        print(f'{i}. {especialidade}')
    
    try:
        escolha = int(input("\nEscolha a especialidade (número): "))
        if escolha < 1 or escolha > len(especialidades):
            print("Opção inválida.")
            input("Pressione ENTER para voltar...")
            return
    except:
        print("Entrada inválida. Digite apenas números.")
        input("Pressione ENTER para voltar...")
        return
    
    especialidade_escolhida = especialidades[escolha-1]
    
    print(f'\nMédicos disponíveis para {especialidade_escolhida}:')
    for i, medico in enumerate(medicos[especialidade_escolhida], 1):
        print(f'{i}. {medico}')
    
    try:
        escolha_medico = int(input("\nEscolha o médico (número): "))
        if escolha_medico < 1 or escolha_medico > len(medicos[especialidade_escolhida]):
            print("Opção inválida.")
            input("Pressione ENTER para voltar...")
            return
    except:
        print("Entrada inválida. Digite apenas números.")
        input("Pressione ENTER para voltar...")
        return
    
    medico_escolhido = medicos[especialidade_escolhida][escolha_medico-1]
    
    data = input("\nData da consulta (DD/MM/AAAA): ")
    while not validar_data(data):
        print("Data inválida. Use o formato DD/MM/AAAA e uma data futura válida.")
        data = input("Data da consulta (DD/MM/AAAA): ")
    
    horarios_ocupados = []
    for consulta in consultas:
        if (consulta["medico"] == medico_escolhido and 
            consulta["data"] == data and 
            consulta["status"] == "agendada"):
            horarios_ocupados.append(consulta["hora"])
    
    horarios_disponiveis_medico = [h for h in horarios_disponiveis if h not in horarios_ocupados]
    
    if not horarios_disponiveis_medico:
        print(f'\nNão há horários disponíveis para {medico_escolhido} na data {data}.')
        sugerir = input("Deseja ver sugestões de outros horários? (S/N): ").upper()
        if sugerir == "S":
            recomendacao_horarios(especialidade_escolhida, medico_escolhido)
        input("Pressione ENTER para voltar...")
        return
    
    print("\nHorários disponíveis:")
    for i, horario in enumerate(horarios_disponiveis_medico, 1):
        print(f'{i}. {horario}')
    
    try:
        escolha_horario = int(input("\nEscolha o horário (número): "))
        if escolha_horario < 1 or escolha_horario > len(horarios_disponiveis_medico):
            print("Opção inválida.")
            input("Pressione ENTER para voltar...")
            return
    except:
        print("Entrada inválida. Digite apenas números.")
        input("Pressione ENTER para voltar...")
        return
    
    hora_escolhida = horarios_disponiveis_medico[escolha_horario-1]
    
    nova_consulta = {
        "cpf": usuario_logado["cpf"],
        "nome_paciente": usuario_logado["nome"],
        "especialidade": especialidade_escolhida,
        "medico": medico_escolhido,
        "data": data,
        "hora": hora_escolhida,
        "status": "agendada"
    }
    
    consultas.append(nova_consulta)
    
    print(f'\nConsulta agendada com sucesso para {data} às {hora_escolhida} com {medico_escolhido}.')
    notificacao_consulta(nova_consulta)
    input("Pressione ENTER para voltar ao menu...")

# Função para visualizar consultas agendadas do usuário logado
def visualizar_consultas():
    limpar_tela()
    print("===== MINHAS CONSULTAS =====")
    
    consultas_usuario = [c for c in consultas if c["cpf"] == usuario_logado["cpf"] and c["status"] == "agendada"]
    
    if not consultas_usuario:
        print("\nVocê não possui consultas agendadas.")
        ver_historico = input("Deseja ver o histórico de consultas? (S/N): ").upper()
        if ver_historico == "S":
            historico_consultas()
        input("\nPressione ENTER para voltar ao menu...")
        return
    
    print("\nConsultas agendadas:")
    for i, consulta in enumerate(consultas_usuario, 1):
        print(f'{i}. {consulta["data"]} às {consulta["hora"]} - {consulta["especialidade"]} com {consulta["medico"]}')
    
    input("\nPressione ENTER para voltar ao menu...")

# Função para cancelar uma consulta agendada
def cancelar_consulta():
    limpar_tela()
    print("===== CANCELAR CONSULTA =====")
    
    consultas_usuario = [c for c in consultas if c["cpf"] == usuario_logado["cpf"] and c["status"] == "agendada"]
    
    if not consultas_usuario:
        print("\nVocê não possui consultas agendadas para cancelar.")
        input("Pressione ENTER para voltar...")
        return
    
    print("\nConsultas agendadas:")
    for i, consulta in enumerate(consultas_usuario, 1):
        print(f'{i}. {consulta["data"]} às {consulta["hora"]} - {consulta["especialidade"]} com {consulta["medico"]}')
    
    try:
        escolha = int(input("\nEscolha a consulta que deseja cancelar (número) ou 0 para voltar: "))
        if escolha == 0:
            return
        if escolha < 1 or escolha > len(consultas_usuario):
            print("Opção inválida.")
            input("Pressione ENTER para voltar...")
            return
    except:
        print("Entrada inválida. Digite apenas números.")
        input("Pressione ENTER para voltar...")
        return
    
    consulta_cancelar = consultas_usuario[escolha-1]
    
    confirmacao = input(f'\nConfirma o cancelamento da consulta de {consulta_cancelar["data"]} às {consulta_cancelar["hora"]}? (S/N): ').upper()
    if confirmacao != "S":
        print("Cancelamento abortado.")
        input("Pressione ENTER para voltar...")
        return
    
    for i, consulta in enumerate(consultas):
        if (consulta["cpf"] == consulta_cancelar["cpf"] and
            consulta["data"] == consulta_cancelar["data"] and
            consulta["hora"] == consulta_cancelar["hora"] and
            consulta["medico"] == consulta_cancelar["medico"]):
            consultas[i]["status"] = "cancelada"
            break
    
    print("\nConsulta cancelada com sucesso.")
    input("Pressione ENTER para voltar ao menu...")

# Função para exibir histórico de consultas (agendadas e canceladas)
def historico_consultas():
    limpar_tela()
    print("===== HISTÓRICO DE CONSULTAS =====")
    
    todas_consultas = [c for c in consultas if c["cpf"] == usuario_logado["cpf"]]
    
    if not todas_consultas:
        print("\nVocê não possui histórico de consultas.")
        input("Pressione ENTER para voltar...")
        return
    
    consultas_agendadas = [c for c in todas_consultas if c["status"] == "agendada"]
    consultas_canceladas = [c for c in todas_consultas if c["status"] == "cancelada"]
    
    if consultas_agendadas:
        print("\nConsultas agendadas:")
        for i, consulta in enumerate(consultas_agendadas, 1):
            print(f'{i}. {consulta["data"]} às {consulta["hora"]} - {consulta["especialidade"]} com {consulta["medico"]}')
    
    if consultas_canceladas:
        print("\nConsultas canceladas:")
        for i, consulta in enumerate(consultas_canceladas, 1):
            print(f'{i}. {consulta["data"]} às {consulta["hora"]} - {consulta["especialidade"]} com {consulta["medico"]}')
    
    input("\nPressione ENTER para voltar...")

# Função para exibir notificação de consulta marcada
def notificacao_consulta(consulta):
    print("\n📱 NOTIFICAÇÃO 📱")
    print(f'Olá, {consulta["nome_paciente"]}!')
    print(f'Sua consulta foi agendada para {consulta["data"]} às {consulta["hora"]}')
    print(f'Especialidade: {consulta["especialidade"]}')
    print(f'Médico: {consulta["medico"]}')
    print("Lembre-se de chegar com 15 minutos de antecedência.")
    print("Caso precise cancelar, acesse o menu 'Cancelar Consulta'.")

# Função que sugere outros horários disponíveis para o médico escolhido
def recomendacao_horarios(especialidade, medico):
    print("\n===== RECOMENDAÇÃO DE HORÁRIOS =====")
    print(f"Buscando horários alternativos para {medico}...")
    
    horarios_encontrados = False
    
    for dia_offset in range(1, 8):
        dia, mes, ano = "01", "01", "2025"
        try:
            dia, mes, ano = input("Digite uma data base para busca (DD/MM/AAAA): ").split("/")
        except:
            print("Formato de data inválido, usando data padrão.")
        
        dia = int(dia) + dia_offset
        if dia > 30:
            dia = dia - 30
            mes = int(mes) + 1
            if mes > 12:
                mes = 1
                ano = int(ano) + 1
        
        data_sugerida = f"{dia:02d}/{mes:02d}/{ano}"
        
        horarios_ocupados = []
        for consulta in consultas:
            if (consulta["medico"] == medico and 
                consulta["data"] == data_sugerida and 
                consulta["status"] == "agendada"):
                horarios_ocupados.append(consulta["hora"])
        
        horarios_disponiveis_medico = [h for h in horarios_disponiveis if h not in horarios_ocupados]
        
        if horarios_disponiveis_medico:
            print(f"\nHorários disponíveis para {medico} em {data_sugerida}:")
            for horario in horarios_disponiveis_medico:
                print(f"- {horario}")
            horarios_encontrados = True
    
    if not horarios_encontrados:
        print("\nNão foram encontrados horários disponíveis nos próximos 7 dias.")
        print("Tente uma data mais distante ou outro médico.")

# Função que mostra médicos disponíveis de uma especialidade
def busca_especialidade():
    limpar_tela()
    print("===== BUSCA POR ESPECIALIDADE =====")
    
    print("\nEspecialidades disponíveis:")
    for i, especialidade in enumerate(especialidades, 1):
        print(f"{i}. {especialidade}")
    
    try:
        escolha = int(input("\nEscolha a especialidade (número): "))
        if escolha < 1 or escolha > len(especialidades):
            print("Opção inválida.")
            input("Pressione ENTER para voltar...")
            return
    except:
        print("Entrada inválida. Digite apenas números.")
        input("Pressione ENTER para voltar...")
        return
    
    especialidade_escolhida = especialidades[escolha-1]
    
    print(f"\nMédicos disponíveis para {especialidade_escolhida}:")
    for medico in medicos[especialidade_escolhida]:
        print(f"- {medico}")
    
    input("\nPressione ENTER para voltar ao menu...")

def menu_consultas():
    while True:
        limpar_tela()
        print("===== MENU DE CONSULTAS =====")
        print("1. Marcar Consulta")
        print("2. Visualizar Minhas Consultas")
        print("3. Cancelar Consulta")
        print("4. Histórico de Consultas")
        print("5. Buscar por Especialidade")
        print("6. Voltar ao Menu Principal")
        
        opcao = input("\nEscolha uma opção: ")
        
        if opcao == "1":
            marcar_consulta()
        elif opcao == "2":
            visualizar_consultas()
        elif opcao == "3":
            cancelar_consulta()
        elif opcao == "4":
            historico_consultas()
        elif opcao == "5":
            busca_especialidade()
        elif opcao == "6":
            break
        else:
            print("Opção inválida!")
            input("Pressione ENTER para continuar...")



# Função para listar todos os usuários cadastrados
def listar_usuarios():
    limpar_tela()
    print("===== LISTAR USUÁRIOS =====")
    if not usuarios:
        print("Nenhum usuário cadastrado.")
        input("Pressione ENTER para voltar...")
        return
    for i, usuario in enumerate(usuarios, 1):
        print(f'{i}. Nome: {usuario["nome"]}, CPF: {usuario["cpf"]}, Telefone: {usuario["telefone"]}')
    input("Pressione ENTER para voltar...")

# Função para atualizar dados de um usuário (em memória)
def atualizar_usuario():
    limpar_tela()
    print("===== ATUALIZAR USUÁRIO =====")
    cpf_busca = input("Digite o CPF do usuário que deseja atualizar: ")
    if not validar_cpf(cpf_busca):
        print("CPF inválido.")
        input("Pressione ENTER para voltar...")
        return

    usuario_encontrado = None
    for usuario in usuarios:
        if usuario["cpf"] == cpf_busca:
            usuario_encontrado = usuario
            break

    if usuario_encontrado:
        print(f'Usuário encontrado: {usuario_encontrado["nome"]}')
        novo_nome = input(f'Novo nome (atual: {usuario_encontrado["nome"]}): ')
        if novo_nome and len(novo_nome) >= 5:
            usuario_encontrado["nome"] = novo_nome
        else:
            print("Nome inválido ou muito curto. Mantendo o nome atual.")

        novo_telefone = input(f'Novo telefone (atual: {usuario_encontrado["telefone"]}): ')
        if novo_telefone and validar_telefone(novo_telefone):
            usuario_encontrado["telefone"] = novo_telefone
        else:
            print("Telefone inválido. Mantendo o telefone atual.")

        nova_senha = input("Nova senha (deixe em branco para manter a atual): ")
        if nova_senha:
            while len(nova_senha) < 4:
                print("Senha muito curta. Digite uma senha com pelo menos 4 caracteres.")
                nova_senha = input("Nova senha: ")
            confirmacao_senha = input("Confirme a nova senha: ")
            if nova_senha == confirmacao_senha:
                usuario_encontrado["senha"] = nova_senha
                print("Senha atualizada com sucesso!")
            else:
                print("As senhas não coincidem. Senha não alterada.")
        
        print("Usuário atualizado com sucesso!")
    else:
        print("Usuário não encontrado.")
    input("Pressione ENTER para voltar...")

# Função para excluir um usuário pelo CPF (em memória)
def excluir_usuario():
    limpar_tela()
    print("===== EXCLUIR USUÁRIO =====")
    cpf_busca = input("Digite o CPF do usuário que deseja excluir: ")
    if not validar_cpf(cpf_busca):
        print("CPF inválido.")
        input("Pressione ENTER para voltar...")
        return

    usuario_encontrado = None
    for usuario in usuarios:
        if usuario["cpf"] == cpf_busca:
            usuario_encontrado = usuario
            break

    if usuario_encontrado:
        confirmacao = input(f'Tem certeza que deseja excluir o usuário {usuario_encontrado["nome"]} (CPF: {usuario_encontrado["cpf"]})? (S/N): ').upper()
        if confirmacao == "S":
            usuarios.remove(usuario_encontrado)
            print("Usuário excluído com sucesso!")
        else:
            print("Exclusão cancelada.")
    else:
        print("Usuário não encontrado.")
    input("Pressione ENTER para voltar...")


# Cria tabela no Banco de dados
def criar_tabela_usuarios_oracle(cursor, conn):
   
    try:
        cursor.execute("""
            BEGIN
                EXECUTE IMMEDIATE '
                    CREATE TABLE usuarios_db (
                        id NUMBER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
                        nome VARCHAR2(100),
                        cpf VARCHAR2(11),
                        telefone VARCHAR2(20),
                        data_cadastro DATE
                    )
                ';
            EXCEPTION
                WHEN OTHERS THEN
                    IF SQLCODE != -955 THEN
                        RAISE;
                    END IF;
            END;
        """)
        conn.commit()
    except Exception as e:
       
        print("Aviso/criação tabela:", e)

# Função para inserir usuário no Oracle
def db_inserir_usuario(cursor, conn):
    limpar_tela()
    print("===== INSERIR USUÁRIO NO BANCO  =====")
    nome = input("Nome completo: ")
    cpf = input("CPF (apenas números): ")
    if not validar_cpf(cpf):
        print("CPF inválido.")
        input("Pressione ENTER para voltar...")
        return
    telefone = input("Telefone (apenas números com DDD): ")
    if not validar_telefone(telefone):
        print("Telefone inválido.")
        input("Pressione ENTER para voltar...")
        return
    data_cadastro = datetime.now()
    try:
        cursor.execute("INSERT INTO usuarios_db (nome, cpf, telefone, data_cadastro) VALUES (:1, :2, :3, :4)",
                       (nome, cpf, telefone, data_cadastro))
        conn.commit()
        print("Usuário inserido no banco com sucesso!")
    except Exception as e:
        print("Erro ao inserir no banco:", e)
    input("Pressione ENTER para continuar...")


def db_listar_usuarios(cursor):
    limpar_tela()
    print("===== LISTAR USUÁRIOS (ORACLE) =====")
    try:
        cursor.execute("SELECT id, nome, cpf, telefone, data_cadastro FROM usuarios_db ORDER BY id")
        rows = cursor.fetchall()
        if not rows:
            print("Nenhum usuário no banco.")
            input("Pressione ENTER para voltar...")
            return
        df = pd.DataFrame(rows, columns=["ID", "Nome", "CPF", "Telefone", "Data Cadastro"])
        
        if not df.empty:
            df["Data Cadastro"] = df["Data Cadastro"].apply(lambda x: x.strftime("%Y-%m-%d %H:%M:%S") if x is not None else "")
        print(df.to_string(index=False))
    except Exception as e:
        print("Erro ao listar usuários no banco:", e)
    input("Pressione ENTER para voltar...")

# Função para atualizar usuário no Oracle
def db_atualizar_usuario(cursor, conn):
    limpar_tela()
    print("===== ATUALIZAR USUÁRIO (ORACLE) =====")
    id_user = input("Digite o ID do usuário no banco: ")
    novo_nome = input("Novo nome (deixe em branco para manter): ")
    novo_telefone = input("Novo telefone (deixe em branco para manter): ")
    
    campos = []
    valores = []
    if novo_nome:
        campos.append("nome = :{}".format(len(valores) + 1))
        valores.append(novo_nome)
    if novo_telefone:
        campos.append("telefone = :{}".format(len(valores) + 1))
        valores.append(novo_telefone)
    if not campos:
        print("Nenhuma alteração informada.")
        input("Pressione ENTER para voltar...")
        return
    valores.append(id_user)
    sql = "UPDATE usuarios_db SET " + ", ".join(campos) + " WHERE id = :{}".format(len(valores))
    try:
        cursor.execute(sql, tuple(valores))
        conn.commit()
        print("Usuário atualizado no banco com sucesso!")
    except Exception as e:
        print("Erro ao atualizar no banco:", e)
    input("Pressione ENTER para voltar...")

# Função para excluir usuário no Oracle
def db_excluir_usuario(cursor, conn):
    limpar_tela()
    print("===== EXCLUIR USUÁRIO (ORACLE) =====")
    id_user = input("Digite o ID do usuário que deseja excluir no banco: ")
    confirm = input(f"Confirma exclusão do usuário ID {id_user}? (S/N): ").upper()
    if confirm != "S":
        print("Exclusão cancelada.")
        input("Pressione ENTER para voltar...")
        return
    try:
        cursor.execute("DELETE FROM usuarios_db WHERE id = :1", (id_user,))
        conn.commit()
        print("Usuário excluído do banco com sucesso!")
    except Exception as e:
        print("Erro ao excluir do banco:", e)
    input("Pressione ENTER para voltar...")

# Função para exportar usuários do Oracle para JSON
def db_exportar_json(cursor):
    limpar_tela()
    print("===== EXPORTAR USUÁRIOS (ORACLE -> JSON) =====")
    try:
        cursor.execute("SELECT id, nome, cpf, telefone, data_cadastro FROM usuarios_db ORDER BY id")
        rows = cursor.fetchall()
        if not rows:
            print("Nenhum dado para exportar.")
            input("Pressione ENTER para voltar...")
            return
        df = pd.DataFrame(rows, columns=["ID", "Nome", "CPF", "Telefone", "Data Cadastro"])
        df["Data Cadastro"] = df["Data Cadastro"].apply(lambda x: x.strftime("%Y-%m-%d %H:%M:%S") if x is not None else "")
        df.to_json("usuarios.json", orient="records", indent=4, force_ascii=False)
        print("Dados exportados para 'usuarios.json' com sucesso!")
    except Exception as e:
        print("Erro ao exportar:", e)
    input("Pressione ENTER para voltar...")

# Submenu para operações no Oracle 
def menu_gerenciar_usuarios_banco():
    
    try:
        conn = oracledb.connect(
            user="",
            password="",
            dsn="oracle.db.elephantsql.com:5432/your_db_name"
        )
        cursor = conn.cursor()
        print("Conexão bem-sucedida!")
    except Exception as e:
        print("Erro na conexão:", e)
        input("Pressione ENTER para voltar...")
        return

    criar_tabela_usuarios_oracle(cursor, conn)

    while True:
        limpar_tela()
        print("===== GERENCIAR USUÁRIOS COM O BANCO DE DADOS =====")
        print("1. Inserir usuário no banco")
        print("2. Listar usuários do banco")
        print("3. Atualizar usuário no banco")
        print("4. Excluir usuário do banco")
        print("5. Exportar usuários do banco para JSON")
        print("6. Voltar")

        opcao = input("\nEscolha uma opção: ")
        if opcao == "1":
            db_inserir_usuario(cursor, conn)
        elif opcao == "2":
            db_listar_usuarios(cursor)
        elif opcao == "3":
            db_atualizar_usuario(cursor, conn)
        elif opcao == "4":
            db_excluir_usuario(cursor, conn)
        elif opcao == "5":
            db_exportar_json(cursor)
        elif opcao == "6":
            break
        else:
            print("Opção inválida!")
            input("Pressione ENTER para continuar...")

    cursor.close()
    conn.close()

# Menu de gerenciamento de usuários

def menu_gerenciar_usuarios():
    while True:
        limpar_tela()
        print("===== GERENCIAR USUÁRIOS =====")
        print("1. Listar Usuários")
        print("2. Atualizar Usuário")
        print("3. Excluir Usuário")
        print("4. Gerenciar Usuários com Banco de Dados")
        print("5. Voltar ao Menu Principal")
        
        opcao = input("\nEscolha uma opção: ")
        
        if opcao == "1":
            listar_usuarios()
        elif opcao == "2":
            atualizar_usuario()
        elif opcao == "3":
            excluir_usuario()
        elif opcao == "4":
            
            menu_gerenciar_usuarios_banco()
        elif opcao == "5":
            break
        else:
            print("Opção inválida!")
            input("Pressione ENTER para continuar...")


# Menu principal do sistema

def menu_principal():
    while True:
        limpar_tela()
        print("===== SISTEMA DE MARCAÇÃO DE CONSULTAS =====")
        print("1. Gerenciar Consultas")
        print("2. Gerenciar Usuários")
        print("3. Meu Perfil")
        print("4. Sair")
        
        opcao = input("\nEscolha uma opção: ")
        
        if opcao == "1":
            menu_consultas()
        elif opcao == "2":
            menu_gerenciar_usuarios()
        elif opcao == "3":
            perfil_usuario()
        elif opcao == "4":
            global usuario_logado
            usuario_logado = None
            print("\nLogout realizado com sucesso.")
            input("Pressione ENTER para continuar...")
            break
        else:
            print("Opção inválida!")
            input("Pressione ENTER para continuar...")

# Função que exibe e permite atualizar dados do perfil do usuário logado 
def perfil_usuario():
    limpar_tela()
    print("===== MEU PERFIL =====")
    if not usuario_logado:
        print("Nenhum usuário logado.")
        input("Pressione ENTER para voltar...")
        return

    print(f'\nNome: {usuario_logado["nome"]}')
    print(f'CPF: {usuario_logado["cpf"]}')
    print(f'Telefone: {usuario_logado["telefone"]}')
    
    opcao = input("\n1. Alterar telefone\n2. Voltar ao menu\n\nEscolha uma opção: ")
    
    if opcao == "1":
        novo_telefone = input("\nNovo telefone (apenas números com DDD): ")
        while not validar_telefone(novo_telefone):
            print("Telefone inválido. Digite apenas números (10 ou 11 dígitos com DDD).")
            novo_telefone = input("Novo telefone (apenas números com DDD): ")
        
        for i, usuario in enumerate(usuarios):
            if usuario["cpf"] == usuario_logado["cpf"]:
                usuarios[i]["telefone"] = novo_telefone
                usuario_logado["telefone"] = novo_telefone
                print("\nTelefone alterado com sucesso!")
                break
        
        input("Pressione ENTER para voltar...")
    elif opcao == "2":
        return
    else:
        print("Opção inválida!")
        input("Pressione ENTER para continuar()")


# Execução principal do programa

if __name__ == "__main__":
    while True:
        limpar_tela()
        
        print("===== BEM-VINDO AO SISTEMA DE CONSULTAS =====\n")
        print("1. Login")
        print("2. Cadastrar Novo Usuário")
        print("3. Sair")
        
        opcao = input("\nEscolha uma opção: ")
        
        if opcao == "1":
            if login():
                menu_principal()
        elif opcao == "2":
            cadastrar_usuario()
        elif opcao == "3":
            print("\nSaindo do sistema...")
            break
        else:
            print("Opção inválida!")
            input("Pressione ENTER para continuar...")
