# 01 | A rede que não podia morrer | cor: violeta | humor: misterio

## c01a | Santa Monica, 1960
@capitulo {"num": 1, "titulo": "A rede que não podia morrer", "anos": "1960–1983"}

@ano {"ano": 1960, "local": "Santa Monica, Califórnia", "a2": "us"}
Começa com medo. No início dos anos sessenta, Estados Unidos e União Soviética apontavam mísseis nucleares um para o outro.

@pessoa {"nome": "Paul Baran", "papel": "Engenheiro da RAND Corporation", "local": "Santa Monica, EUA", "a2": "us", "ano": "1926–2011"}
Num instituto de pesquisa chamado RAND, um engenheiro chamado Paul Baran se fez uma pergunta incômoda: se uma bomba destruísse uma central telefônica, como os militares continuariam se comunicando?

@rede_tipos {"etapa": "centralizada"}
A rede telefônica da época era centralizada. Tudo passava por poucos nós. Bastava destruir um deles para cortar o país ao meio.

@rede_tipos {"etapa": "distribuida"}
A ideia de Baran foi uma rede distribuída, como uma malha de pesca: cada ponto ligado a vários vizinhos. Se um ponto sumisse, a mensagem simplesmente encontraria outro caminho.

@pacotes {"modo": "quebra"}
E havia um segundo truque. Em vez de mandar a mensagem inteira de uma vez, ela seria picada em pequenos blocos, cada um com o endereço de destino, viajando por caminhos diferentes e sendo remontada no final.

@frase {"texto": "Ninguém quis.", "destaque": ["Ninguém"]}
Baran publicou a ideia em 1964. A companhia telefônica americana, a AT&T, achou aquilo um absurdo. A rede de Baran nunca foi construída.

## c01b | Londres, 1965
@globo {"foco": [-0.13, 51.5], "zoom": 3.2, "pinos": [["Teddington (NPL)", -0.34, 51.42]], "destaque": ["gb"]}
Do outro lado do Atlântico, sem saber de Baran, um físico britânico chegou à mesma ideia.

@pessoa {"nome": "Donald Davies", "papel": "Físico do National Physical Laboratory", "local": "Teddington, Reino Unido", "a2": "gb", "ano": "1924–2000"}
Donald Davies trabalhava no Laboratório Nacional de Física, perto de Londres. Ele não pensava em guerra, e sim em computadores caros que ficavam ociosos. Em 1965, deu um nome aos pequenos blocos de dados: pacotes.

@frase {"texto": "pacote", "destaque": ["pacote"], "estilo": "dicionario", "sub": "packet · Donald Davies, 1965"}
A palavra pegou. Até hoje, cada foto, cada mensagem e cada vídeo que atravessa a internet viaja picado em pacotes.

## c01c | LO
@globo {"foco": [-120, 36], "zoom": 4.5, "destaque": ["us"], "pinos": [["UCLA", -118.44, 34.07], ["SRI (Stanford)", -122.18, 37.46]], "arcos": [[-118.44, 34.07, -122.18, 37.46]]}
Quem juntou as peças foi a ARPA, a agência de pesquisa do Pentágono. Um engenheiro chamado Larry Roberts desenhou uma rede para ligar computadores de universidades: a ARPANET.

@pessoa {"nome": "Larry Roberts", "papel": "Gerente do projeto ARPANET na ARPA", "local": "Washington, EUA", "a2": "us", "ano": "1967"}
Roberts juntou as ideias de Baran e de Davies e encomendou a uma empresa de Cambridge, a BBN, pequenos computadores dedicados a encaminhar pacotes. A equipe de Frank Heart construiu essas máquinas, chamadas IMPs, os avós dos roteadores que hoje estão em cada casa.

@ano {"ano": 1969, "local": "Los Angeles, Califórnia", "a2": "us", "data": "29 de outubro, 22h30"}
Na noite de 29 de outubro de 1969, no laboratório do professor Leonard Kleinrock, na Universidade da Califórnia em Los Angeles, um estudante chamado Charley Kline se sentou diante de um terminal.

@terminal {"linhas": ["> L", "> O", "> G", "*** SISTEMA CAIU ***"], "local": "UCLA → SRI · 29/10/1969"}
Ele queria entrar num computador do Instituto de Pesquisa de Stanford, a quinhentos quilômetros dali. Digitou L. Chegou. Digitou O. Chegou. Na letra G, o computador do outro lado travou.

@frase {"texto": "LO", "destaque": ["LO"], "estilo": "gigante"}
A primeira mensagem da história da internet foi, por acidente, "LO". Uma hora depois, consertaram o sistema e a conexão completa funcionou.

@pessoa {"nome": "Leonard Kleinrock", "papel": "Professor da UCLA, pioneiro da teoria das redes de pacotes", "local": "Los Angeles, EUA", "a2": "us", "ano": "1934–"}
Kleinrock gosta de lembrar que "LO" é o começo de "Lo and behold", algo como "e eis que surge". Sem querer, a máquina anunciou a si mesma.

## c01d | A língua comum
@linha_tempo {"titulo": "A ARPANET cresce", "eventos": [["1969", "4 computadores ligados"], ["1971", "Ray Tomlinson manda o primeiro e-mail entre máquinas e escolhe o @"], ["1973", "Ligações com a Noruega e a Inglaterra"], ["1974", "Cerf e Kahn propõem o TCP"]]}
A rede cresceu. Em 1971, um programador chamado Ray Tomlinson mandou o primeiro e-mail entre computadores diferentes e escolheu o símbolo arroba para separar o nome da pessoa do nome da máquina.

@pessoa {"nome": "Elizabeth Feinler", "papel": "Diretora do Network Information Center, no SRI", "local": "Menlo Park, EUA", "a2": "us", "ano": "1972"}
Alguém precisava organizar aquela rede que crescia. No Instituto de Pesquisa de Stanford, Elizabeth Feinler, conhecida como Jake, comandava o centro de informações da ARPANET: a lista de quem estava ligado, com nomes e endereços de cada máquina. Foi a equipe dela que, anos depois, passou a administrar terminações como ponto com, ponto org e ponto gov.

@pessoa {"nome": "Jon Postel", "papel": "Editor dos documentos técnicos da internet", "local": "Los Angeles, EUA", "a2": "us", "ano": "1943–1998"}
E havia Jon Postel, um pesquisador de barba comprida da Califórnia que, por quase trinta anos, editou os documentos técnicos da rede e distribuiu à mão os números que identificam cada máquina. Durante anos, a coordenação de endereços da internet foi, na prática, o trabalho de uma pessoa.

@pessoa {"nome": "Norman Abramson", "papel": "Criador da ALOHAnet", "local": "Honolulu, Havaí", "a2": "us", "ano": "1971"}
Ao mesmo tempo, outras redes nasciam longe dali. No Havaí, o professor Norman Abramson ligou por rádio os campi da universidade espalhados pelas ilhas: a ALOHAnet, de 1971. Em vez de fios, ondas de rádio, e uma regra simples para lidar com mensagens que se atropelavam.

@pessoa {"nome": "Bob Metcalfe", "papel": "Criador da Ethernet, no Xerox PARC", "local": "Palo Alto, EUA", "a2": "us", "ano": "1973"}
Inspirado pela ALOHAnet, um engenheiro do centro de pesquisas da Xerox em Palo Alto, Bob Metcalfe, inventou em 1973 a Ethernet, o jeito de ligar computadores numa mesma sala. O cabo azul que ainda chega a muitos computadores é neto daquela ideia.

@pessoa {"nome": "Vint Cerf e Bob Kahn", "papel": "Criadores do protocolo TCP/IP", "local": "Stanford e ARPA, EUA", "a2": "us", "ano": "1974"}
Mas surgiu um problema: redes diferentes não conversavam entre si. Em 1974, dois engenheiros, Vint Cerf e Bob Kahn, publicaram a solução: um protocolo comum, uma espécie de idioma universal para as máquinas.

@pacotes {"modo": "protocolo"}
O TCP/IP faz duas coisas. Uma parte cuida do endereço, para o pacote chegar. A outra confere se nada se perdeu no caminho e pede de novo o que faltou.

@ano {"ano": 1983, "local": "Toda a ARPANET", "data": "1º de janeiro"}
No dia 1º de janeiro de 1983, todas as máquinas da ARPANET passaram a falar TCP/IP ao mesmo tempo. Muitos consideram essa a verdadeira data de nascimento da internet.

@frase {"texto": "Uma rede de redes.", "destaque": ["redes"]}
A partir daquele dia, qualquer rede do mundo podia se ligar às outras. A internet não tinha dono, não tinha centro e, como Baran queria, não podia ser destruída por uma única bomba.

@pessoa {"nome": "Radia Perlman", "papel": "Engenheira da Digital Equipment Corporation", "local": "Massachusetts, EUA", "a2": "us", "ano": "1985"}
Dentro de cada prédio, as redes locais também precisavam de regras. Em 1985, Radia Perlman, engenheira da Digital Equipment Corporation, resolveu um problema que derrubava redes inteiras: quando os aparelhos que ligam um trecho de cabo ao outro formavam um círculo, as mensagens ficavam girando sem parar. O algoritmo dela, a árvore de cobertura, escolhe sozinho quais caminhos usar e quais desligar. Ela ainda explicou a ideia num pequeno poema.

@pessoa {"nome": "Paul Mockapetris", "papel": "Criador do DNS", "local": "Califórnia, EUA", "a2": "us", "ano": "1983"}
Faltava uma peça. Decorar números era impossível. Em 1983, Paul Mockapetris criou o sistema de nomes de domínio, o DNS, que traduz um nome fácil de lembrar no número de uma máquina. Toda vez que você digita um endereço, o sistema de Mockapetris trabalha antes de qualquer outra coisa.
