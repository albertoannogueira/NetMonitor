NETMONITOR — UFU | Redes de Computadores
1. Extraia o ZIP. Instale Python 3.10+ para Windows (python.org), com Tcl/Tk.
2. Abra a pasta no VS Code ou PowerShell. Execute: py app.py
   Ou clique duas vezes em ABRIR.bat. Demonstração não exige bibliotecas extras.
3. Para captura real: instale Npcap (https://npcap.com/#download), depois execute
   py -m pip install -r requirements.txt
   Abra PowerShell como administrador se necessário, entre na pasta e rode py app.py.
4. Selecione a interface Wi-Fi/Ethernet ativa e clique Captura real. Em outro terminal,
   execute ping -4 1.1.1.1 e nslookup example.com; abra um site autorizado.
5. Pare, filtre e exporte CSV. O gráfico representa todos os registros retidos;
   tabela mostra os 300 mais recentes do filtro; CSV exporta todos os filtrados.
6. Testes: py -m unittest -v. Demonstração gera 5 registros/s aproximadamente,
   em sequência TCP, UDP, ICMP, com IPs reservados para documentação.
7. Capture apenas tráfego autorizado. Não há armazenamento de conteúdo de pacotes.
   Limites: 5000 registros retidos, fila de 5000; pode perder pacotes sob carga.
   ICMPv6 é classificado como OUTROS. Não há garantia de observar outros dispositivos.
