from database.db_connect import get_connection

def format_sql_list(sqls_input):
    """Formata os comandos da injeção para sempre ser uma lista validada"""
    def sanitize(cmd):
        cmd_upper = cmd.upper()
        if "DROP " in cmd_upper:
            raise Exception(f"Comando destrutivo bloqueado por segurança (DROP): {cmd}")
        if "DELETE " in cmd_upper and " WHERE " not in cmd_upper:
            raise Exception(f"Comando crítico bloqueado (DELETE sem WHERE): {cmd}")
        if "UPDATE " in cmd_upper and " WHERE " not in cmd_upper:
            raise Exception(f"Comando crítico bloqueado (UPDATE sem WHERE): {cmd}")
        return cmd.strip()

    if isinstance(sqls_input, str):
         return [sanitize(cmd) for cmd in sqls_input.split(';') if cmd.strip()]
    elif isinstance(sqls_input, list):
         return [sanitize(cmd) for cmd in sqls_input if isinstance(cmd, str) and cmd.strip()]
    return []

def execute_on_bases(token, sqls_dict):
    """
    Itera pelas bases na ordem rigorosa predefinida e executa as listas de SQL associadas a cada tipo.
    Retorna o relatório resumido agrupado por base.
    """
    ordem_execucao = ['GERENCIAL', 'FISCAL', 'XML']
    relatorio_bases = {}
    
    for db_type in ordem_execucao:
        # Pega a lista enviada em "GERENCIAL", depois "FISCAL", etc..
        sqls_input = sqls_dict.get(db_type)
        if not sqls_input:
            continue
            
        commands = format_sql_list(sqls_input)
        if not commands: # ignora caso array esteja vazio
            continue
            
        try:
            conn = get_connection(token, db_type)
            cursor = conn.cursor()
            
            returns_data = []
            for cmd in commands:
                cursor.execute(cmd)
                # Se for SELECT ou INSERT com RETURNING, captura o resultado e transforma em dicionário listado
                if cursor.description:
                    columns = [desc[0] for desc in cursor.description]
                    rows = cursor.fetchall()
                    result = [dict(zip(columns, row)) for row in rows]
                    returns_data.append(result)
            
            conn.commit()
            conn.close()
            
            relatorio_bases[db_type] = {
                "status": "success", 
                "message": f"Executado com sucesso ({len(commands)} comandos)."
            }
            if returns_data:
                relatorio_bases[db_type]["returns"] = returns_data
                
        except Exception as e:
            # Em caso de erro estrito de script mal formado, rola para trás e protege o banco
            try:
                conn.rollback()
                conn.close()
            except:
                pass
                
            relatorio_bases[db_type] = {
                "status": "error", 
                "message": str(e)
            }
            # Aqui ele registrará o erro da base específica, mas a instrução for prosseguirá 
            # na próxima base independentemente (Ex: Falhou Gerencial, mas roda nas outras que tiver).
            
    return relatorio_bases
