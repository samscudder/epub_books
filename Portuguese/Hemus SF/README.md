# epubs_fc_hemus

## O projeto

Em Novembro de 2025, comecei a scanear e preservar digitalmente as versões mais recentes da FC Hemus, para ler no Kindle.

Estou digitalizando com um scanner de mesa OpticBook 3800L, e usando o software que acompanhou o scanner (Abbyy Fine Reader 12 Sprint) para fazer o OCR.

Estou fazendo versões em EPUB, porque podem ser facilmente editados e convertidos para outros formatos. Para gerar os epub, basta navegar até a pasta `src` e rodar o script de PowerShell `build.ps1`.

A melhor forma de ler no Kindle é pegar o EPUB e usar o recurso Send to Kindle (https://www.amazon.com.br/sendtokindle), que será automaticamente convertido e enviado para seu Kindle. Caso tenha ativado o recursos de ver a capa do livro quando desligar o Kindle, funciona corretamente, assim como fontes embarcadas no livro.

Existe um software gratuito que pode fazer a conversão, mas não tenho tido resultados tão bons, além do fato dele adicionar um monte de porcaria no código fonte do livro, e de você precisar transferir para o Kindle por esse software para funcionar a capa do livro.

## A Série

A **Hemus - Editora e Livraria**, na década de 1970, traduziu e publicou vários livros de ficção científica, a maioria de Isaac Asimov. As traduções foram realizadas por várias pessoas diferentes, e na época ainda não era usado o ISBN no Brasil para identificar livros. Na década de 80, a coleção foi expandida posteriormente e quase todos os livros foram relançados com uma nova capa, mais moderna, com uma faixa branca contendo o nome do autor e do livro. Essas versões novas usavam arte de outros livros da época, ocultando o nome do artista.

Algumas das traduções desses clássicos tem mais de 50 anos, e, se encontrados, estão em estado bem desgastado.

A **Hemus** foi sucedida pela **Editora Record**, que também lançou uma versão nacional da *Isaac Asimov Magazine* com 25 edições publicadas. Atualmente a **Aleph** tem publicado novas traduções das séries Império Galáctico, Robôs e Fundação de Isaac Asimov.

Nas versões da Hemus, vários títulos foram adaptados. Por exemplo, *The Caves of Steel* virou *Caça aos Robôs*.

Nas informações dos livros normalmente não existe uma data de publicação da edição (ou das várias edições) nacionais.

Este documento será atualizado conforme forem surgindo novas informações.

### Primeiros lançamentos FC Hemus:

![](./docs/iniciais.jpg)

Estes livros tem a honra de serem considerados os dois piores livros de ficção científica já escritos, de acordo com [este artigo em  inglês](https://boards.straightdope.com/t/the-second-worst-sf-book-ever/387877) . Na página de copyright as informações não correspondem aos livros originais, então é possível que não tenham sido autorizados pelos autor, e as mudanças de informações foram para despistar. O autor, Robert P. White não é o nome, e nenhum pseudônimo conhecido, do autor original. Nas publicações do exterior aparece Pel Torro, que é pseudônimo de Lionel Fanthorpe, um padre anglicano inglês.

De qualquer forma, estes livros não apareceram em nenhuma relação posterior de livros. Dentro de Exilado No Espaço, aparece a informação de que foi impressa em 1975.

| Título              | Título original de acordo com o livro | Título original verdadeiro | Tradutor        |
| ------------------- | ------------------------------------- | -------------------------- | --------------- |
| O Exilado do Espaço | Lost in Space                         | The Last Astronaut         | Lauro Blandy    |
| A Galáxia Estranha  | The Foreign Galaxy                    | Galaxy 666                 | Lauro S. Blandy |

### Nova série:

Dentro dos livros existe uma relação de títulos que podem ser comprados até pelos correios. As capas eram todas inéditas, desenhadas por artistas nacionais:

![](./docs/antigos.png)

### Reedições e novos lançamentos:

![Livros de ficção científica da Hemus](./docs/fc_hemus.jpg)

**A Cidade Perdida de Marte** ainda consta na relação de livros que podem ser comprados das ultimas edições mas não foi localizada nenhuma imagem da capa no estilo novo.

Os últimos livros lançados na série foram **Nós Robôs** e **Fundação II** (este com um logotipo novo para FC Hemus).

`Júpiter à Venda`, `Nós, Robôs`, `Nós, os Marcianos`, `O Cair da Noite`, `O Futuro Começou`, e `O Homem Bicentenário` são coletâneas de estórias curtas do Asimov publicadas em revistas.

## Relação Final de Livros

Aqui está uma relação dos livros da série FC Hemus em ordem alfabética por sobrenome do autor e título:

| Título                                                | Título Original                                     | Autor                 | Tradução                                                     |
| ----------------------------------------------------- | --------------------------------------------------- | --------------------- | ------------------------------------------------------------ |
| **827 Era Galáctica**                                 | Pebble in the Sky (1950)                            | Isaac Asimov          | - Agatha M. Auersperg                                        |
| **A Terra Tem Espaço**                                | Earth  is Room Enough (1957)                        | Isaac Asimov          | - Affonso Blacheyre                                          |
| **As Cavernas de Marte**                              | David Starr, Space Ranger (1952)                    | Isaac Asimov          | - Agatha M. Auersperg                                        |
| **As Correntes do Espaço**                            | The Currents of Space (1952)                        | Isaac Asimov          | - Luiz Roberto de Godoi Vidal                                |
| **Caça aos Robôs**                                    | The Caves of Steel (1954)                           | Isaac Asimov          | - Agatha M. Auersperg                                        |
| **Despertar dos Deuses**                              | The Gods Themselves (1972)                          | Isaac Asimov          | - Edith de Carvalho Negraes                                  |
| **Fim da Eternidade**                                 | The End of Eternity (1955)                          | Isaac Asimov          | - Luiz Carlos Ascênio Nunes                                  |
| **Fundação**                                          | Foundation Trilogy (1951-53)                        | Isaac Asimov          | - Eduardo Nunes Fonseca                                      |
| **Fundação II**                                       | Foundation’s Edge (1982)                            | Isaac Asimov          | - Norberto de Paula Lima                                     |
| **Júpiter à Venda**                                   | Buy Jupiter (1975)                                  | Isaac Asimov          | - Attílio Cancian                                            |
| **Nós Robôs**                                         | The Complete Robot (1982)                           | Isaac Asimov          | - Norberto de Paula Lima<br />- Mário Sílvio Molina Caetano  |
| **Nós, os Marcianos**                                 | The Martian Way and Other Stories (1955)            | Isaac Asimov          | - Agatha M. Auersperg                                        |
| **O Cair da Noite**                                   | Nightfall and Other Stories (1969)                  | Isaac Asimov          | - Maria Judith Martins                                       |
| **O Futuro Começou**                                  | The Early Asimov (1972)                             | Isaac Asimov          | - Norberto de Paula Lima<br />- Danusa Scarton Rabello Alves<br />- Valéria Fernandes |
| **O Grande Sol de Mercúrio / Grande Sol de Mercúrio** | Lucky Starr and the Big Sun of Mercury (1956)       | Isaac Asimov          | - Agatha M. Auersperg                                        |
| **O Homem Bicentenário**                              | The Bicentennial Man and Other Stories (1976)       | Isaac Asimov          | - Luiz Roberto S. S. Malta                                   |
| **O Robô de Júpiter**                                 | Lucky Starr and the Moons of Jupiter (1957)         | Isaac Asimov          | - Lindbergh C. de Oliveira                                   |
| **Os Anéis de Saturno**                               | Lucky Starr and the Rings of Saturn (1958)          | Isaac Asimov          | - Agatha M. Auersperg                                        |
| **Os Oceanos de Vênus**                               | Lucky Starr and the Oceans of Venus (1954)          | Isaac Asimov          | - Agatha M. Auersperg                                        |
| **Os Robôs**                                          | The Naked Sun (1957)                                | Isaac Asimov          | - Jonas Carmargo Leite                                       |
| **Para Onde Vamos?**                                  | Where Do We Go From Here? (1971)                    | Isaac Asimov          | - Maria Judith Martins<br />- Danusa Scarton Rabello Alves   |
| **O Vigilante / Vigilante das Estrelas**              | Lucky Starr and the Pirates of the Asteroids (1953) | Isaac Asimov          | - Attílio Cancian                                            |
| **Essas Estrelas São Nossas**                         | We Claim These Stars! (1959)                        | Poul Anderson         | - Affonso Blacheyre                                          |
| **Guerra dos Homens Alados**                          | War of the Wing-Men (1958)                          | Poul Anderson         | - Affonso Blacheyre                                          |
| **Luz de Outra Dimensão**                             | The Light That Never Was (1972)                     | Lloyd Biggle Jr.      | - Maria Judith Martins                                       |
| **250 Séculos Após...**                               | Midsummer Century (1972)                            | James Blish           | - Attílio Cancian                                            |
| **A Cidade Perdida de Marte**                         | I Sing the Body Electric (1969)                     | Ray Bradbury          | - Affonso Blacheyre                                          |
| **E de Espaço**                                       | S is for Space (1966)                               | Ray Bradbury          | - Norberto de Paula Lima                                     |
| **F de  Foguete**                                     | R is for Rocket (1962)                              | Ray Bradbury          | - Norberto de Paula Lima                                     |
| **O Terceiro Planeta**                                | Report on Planet Three (1972)                       | Arthur C. Clarke      | - Attílio Cancian                                            |
| **A Humanidade Artificial**                           | The Overman Culture (1971)                          | Edmund Cooper         | - Agatha Maria Auersperg                                     |
| **Cavalo-Marinho no Céu**                             | Seahorse in the Sky (1969)                          | Edmund Cooper         | - Agatha Maria Auersperg                                     |
| **O Diabólico Cérebro Eletrônico**                    | When Harlie Was One (1972)                          | David Gerrold         | - Agatha Maria Auersperg                                     |
| **Os Homens Moleculares**                             | The Molecule Men (1971)                             | Fred e Geoffrey Hoyle | - Agatha Maria Auersperg                                     |
| **O Terror Rithiano**                                 | The Rithian Terror (1965)                           | Damon Knight          | - Agatha M. Auersperg                                        |
| **Os Cérebros Prateados**                             | The Silver Eggheads (1961)                          | Fritz Leiber          | - Agatha M. Auersperg                                        |
| **Nave Escrava**                                      | Slave Ship (1956)                                   | Frederick Pohl        | - Agatha Auersperg                                           |
| **Boneca do Destino**                                 | Destiny Doll (1971)                                 | Clifford D. Simak     | - Affonso Blacheyre                                          |
| **Cei, o Gigante**                                    | City in the Sky (1974)                              | Curt Siodmak          | - Sandra de Negraes Brisolla                                 |
| **Venus Mais X**                                      | Venus Plus X (1960)                                 | Theodore Sturgeon     | - Agatha M. Auersperg                                        |
| **Exilado do Espaço**                                 | The Last Astronaut                                  | Robert P. White       | - Lauro Blandy                                               |
| **A Galáxia Estranha**                                | Galaxy 666                                          | Robert P. White       | - Lauro S. Blandy                                            |

## Artes das Capas

Nas versões nacionais de livros, geralmente as ilustrações são as mesmas das publicações originais, mas neste caso foram aproveitadas de outros livros também. O artista não está creditado na maioria dos livros, e não sei se eram obtidas permissões para uso das imagens, pois foram cortadas as assinaturas dos artistas. Pesquisando, consegui levantar a seguinte relação de artistas, e onde a arte foi originalmente usada.

Algumas edições dos livros tiveram capas diferentes durante sua existência:

![Variações de Capa](./docs/variacoes_capas.jpg)

Em várias das reedições, ainda consta o nome do artista da versão original na página de Copyright ("Edú", ou "Decio Guedes"), indicando que o miolo pode ser da primeira edição e que foi encapado novamente, ou que foram aproveitados os mesmos fotolitos para as impressões subsequentes, sem alterações.

| Título                                                       | Publicação Original                                          | Artista                    |
| ------------------------------------------------------------ | ------------------------------------------------------------ | -------------------------- |
| **827 Era Galáctica**<br />![](./docs/hemus_827_era_galactica.jpg) | Pebble in the Sky (Fawcett, 1971)<br />![](./docs/pebble_in_the_sky.jpg) | Paul Lehr                  |
| **A Terra Tem Espaço**<br />![](./docs/hemus_a_terra_tem_espaco.jpg) | The Early Asimov Volume 2 (Panther, 1974 )<br />![](./docs/the_early_asimov_2.jpg) | Chris Foss                 |
| **As Cavernas de Marte**<br />![](./docs/hemus_as_cavernas_de_marte.png) | Nine Tomorrows (Fawcett, 1969)<br />![](./docs/nine_tomorrows.jpg) | Paul Lehr                  |
| **As Correntes do Espaço**<br />![](./docs/hemus_as_correntes_do_espaco.jpg) | AudioLP The Green Hills of Earth (Caedmon Records, 1977)<br />![](./docs/the_green_hills_of_earth.jpg) | Frank Kelly Freas          |
| **Caça aos Robôs**<br />![](./docs/hemus_caca_aos_robos.jpg) | I, Robot (Fawcett, 1970)<br />![](./docs/i_robot.jpg)        | John Berkey                |
| **Despertar dos Deuses**<br />![](./docs/hemus_despertar_dos_deuses.jpg) | The Best of Isaac Asimov (Fawcett, 1976)<br />![](./docs/the_best_of_isaac_asimov.jpg) | (Artista não identificado) |
| **Fim da Eternidade**<br />![](./docs/hemus_fim_da_eternidade.jpg) | Foundation and Empire (Panther, 1973)<br />![](./docs/foundation_and_empire.jpg) | Chris Foss                 |
| Fundação<br />![](./docs/hemus_fundacao.jpg)                 | The Stars Like Dust (Fawcett, 1972)<br />![](./docs/the_stars_like_dust.jpg) | Paul Lehr                  |
| **Fundação II**<br />![](./docs/hemus_fundacao_ii.jpg)       | Omni Magazine - Outubro 1982<br />![](./docs/omni_october_1982.jpg) | Dickran Palulian           |
| **Júpiter à Venda**<br />![](./docs/hemus_jupiter_a_venda.jpg) | The Best of Trek (Signet, 1978)<br />![](./docs/the_best_of_trek.jpg) | Eddie Jones                |
| Nós Robôs<br />![](./docs/hemus_nos_robos.jpg)               | Time and Again (Ace, 1976)<br />![](./docs/time_and_again.jpg) | Michael Whelan             |
| **Nós, os Marcianos**<br />![](./docs/hemus_nos_os_marcianos.jpg) | The Asutra (Dell, 1974)<br />![](./docs/the_asutra.jpg)      | Paul Lehr                  |
| **O Cair da Noite**<br />![](./docs/hemus_o_cair_da_noite.jpg) | Through a Glass Clearly (New English Library, 1977)<br />![](./docs/through_a_glass_clearly.jpg) | Tim White                  |
| **O Futuro Começou**<br />![](./docs/hemus_o_futuro_comecou.jpg) | I, Robot (Panther, 1969)<br />![](./docs/i_robot_ii.jpg)     | Unknown                    |
| **O Grande Sol de Mercúrio** (1)<br />![](.//docs/hemus_o_grande_sol_de_mercurio.jpg) | The End of Eternity (Fawcett, 1971)<br />![](./docs/the_end_of_eternity.jpg) | Paul Lehr                  |
| **O Homem Bicentenário**<br />![](./docs/hemus_o_homem_bicentenario.jpg) | Omni Magazine - Maio 1980<br />![](./docs/omni_may_1980.jpg) | Richard Cohen              |
| **O Robô de Júpiter**<br />![](./docs/hemus_o_robo_de_jupiter.jpg) | Lucky Starr and the Moons of Jupiter (Fawcett, 1978)<br />![](./docs/lucky_starr_and_the_moons_of_jupiter.jpg) | John Berney                |
| **Os Anéis de Saturno**<br />![](./docs/hemus_os_aneis_de_saturno.jpg) | View From a Height (Avon, 1975) <br />![](./docs/view_from_a_height.jpg)<br />(Agradecimentos a Johan!) | Dean Ellis                 |
| Os Anéis de Saturno<br />![](./docs/hemus_os_aneis_de_saturno2.jpg) | Lucky Starr and the Rings of Saturn (Fawcett, 1978)<br />![](./docs/lucky_starr_and_the_rings_of_saturn.jpg) | Don Maitz                  |
| **Os Oceanos de Vênus**<br />![](./docs/hemus_os_oceanos_de_venus.jpg) | Lucky Starr and the Oceans of Venus (Fawcett, 1978)<br />![](./docs/lucky_starr_and_the_oceans_of_venus.jpg) | Don Maitz                  |
| **Os Robôs**<br />![](./docs/hemus_os_robos.jpg)             | Arte Original, 1974<br />![](./docs/os_robos.jpg)            | Décio Guedes               |
| Os Robôs<br />![](./docs/hemus_os_robos2.jpg)                | Arte Original (contra-capa), 1974<br />![](./docs/os_robos2.jpg) | Décio Guedes               |
| **Para Onde Vamos?**<br />![](./docs/hemus_para_onde_vamos.jpg) | The Three Stigmata of Palmer Eldritch (MacFadden, 1966)<br />![](./docs/the_three_stigmata_of_palmer_edritch.jpg) | Jack Faragasso             |
| **Vigilante das Estrelas**<br />![](./docs/hemus_vigilante_das_estrelas.jpg) | Buy Jupiter (Panther, 1975)<br />![](./docs/buy_jupiter.jpg) | Peter Andrew Jones         |
| **Essas Estrelas São Nossas**<br />![](./docs/hemus_essas_estrelas_sao_nossas.jpg) | Analog Science Fiction - Abril 1977<br />![](./docs/analog_april_77.jpg) | Vincent DiFate             |
| **Guerra dos Homens Alados**<br />![](./docs/hemus_guerra_dos_homens_alados.jpg) | Hot Stuff #4 (1977)<br />![](./docs/hot_stuff_4.jpg)         | Ken Barr                   |
| **Luz de Outra Dimensão**<br />![](./docs/hemus_luz_de_outra_dimensao.jpg) | The Siege of Wonder (DAW, 1976)<br />![](./docs/the_siege_of_wonder.jpg) | H. R. Van Dongen           |
| **250 Séculos Após...**<br />![](./docs/hemus_250_seculos_apos.jpg) | Pintura *Urban Monad 116* - 1980<br />![](./docs/urban_monad_116.jpg) | Vincent DiFate             |
| A Cidade Perdida de Marte                                    | Arte original, 1975                                          | Décio Guedes               |
| E de Espaço<br />![](./docs/hemus_e_de_espaco.jpg)           | Foundation (Panther, 1960)<br />![](./docs/foundation.jpg)   | Chris Foss                 |
| **F de  Foguete**<br />![](./docs/hemus_f_de_foguete.jpg)    | The Early Asimov Volume 1 (Panther, 1973)<br />![](./docs/the_early_asimov_1.jpg) | Chris Foss                 |
| **O Terceiro Planeta**<br />![](./docs/hemus_o_terceiro_planeta.jpg) | The Martian Way and Other Stories (Fawcett, 1969)<br />![](./docs/the_martian_way.jpg) | Paul  Lehr                 |
| **A Humanidade Artificial**<br />![](./docs/hemus_a_humanidade_artificial.jpg) | Equator (New English Library, 1973)<br />![](./docs/equator.jpg) | Bruce Pennington           |
| **Cavalo-Marinho no Céu**<br />![](./docs/hemus_cavalo-marinho_no_ceu.jpg) | Lucky Starr and the Pirates of the Asteroids (Fawcett, 1978)<br />![](./docs/lucky_star_and_the_pirates_of_the_asteroids.jpg) | John Berkey                |
| **O Diabólico Cérebro Eletrônico**<br />![](./docs/hemus_o_diabolico_cerebro_eletronico.jpg) | Double Star (Signet, 1979)<br />![](./docs/double_star.jpg)  | Vincent DiFate             |
| **Os Homens Moleculares**<br />![](./docs/hemus_os_homens_moleculares.jpg) | The Caves of Steel (Fawcett, 1972)<br />![](./docs/the_caves_of_steel.jpg) | John Berkey                |
| **O Terror Rithiano**<br />![](./docs/hemus_o_terror_rithiano.jpg) | To Live Forever (Ballantine, 1976)<br />![](./docs/to_live_forever.jpg) | Dean Ellis                 |
| **Os Cérebros Prateados**<br />![](./docs/hemus_os_cerebros_prateados.jpg) | In the Wake of Man (Bobbs-Merrill, 1975)<br />![](./docs/in_the_wake_of_man.jpg) | Nick Aristovulos           |
| **Nave Escrava**<br />![](./docs/hemus_nave_escrava.jpg)     | Slave Ship (Ballantine, 1969)<br />![](./docs/slave_ship.jpg) | Robert Foster              |
| **Boneca do Destino**<br />![](./docs/hemus_boneca_do_destino.jpg) | We Who Are About To (Dell, 1977)<br />![](./docs/we_who_are_about_to.jpg) | (Artista não identificado) |
| **Cei, o Gigante**<br />![](./docs/hemus_cei_o_gigante.jpg)  | The Best of Philip K Dick (Ballantine, 1977)<br />![](./docs/the_best_of_philip_k_dick.jpg) | Vincent DiFate             |
| **Venus Mais X**<br />![](./docs/hemus_venus_mais_x.jpg)     | Earth is Room Enough (Fawcett, 1970)<br />![](./docs/earth_is_room_enough.jpg) | Paul Lehr                  |
| **Exilado no Espaço**<br />![](./docs/hemus_exilado_no_espaco.png) |                                                              | Illegible                  |
| **A Galáxia Estranha**<br />![](./docs/hemus_a_galaxia_estranha.png) | Space, Time and Nathaniel (New English Library, 1971)<br />![](./docs/space_time_nathaniel.jpg) | Bruce Pennington           |

## Andamento do projeto

Vou atualizando este documento conforme as atividades são executadas.

Em 2026, ao invés de criar arquivos .xhtml e formatar os epubs na mão, passei a usar arquivos Markdown e usar um conversor para epub. Com isto, diminuiu um pouco o tempo de conversão dos scans nos arquivos epub.

### Resumo

| Etapa       | Realizado | %     |
| ----------- | --------- | ----- |
| Páginas     | 10138     | 100,0 |
| Localizado  | 10138     | 100,0 |
| Scaneadas   | 8747      | 86,3  |
| Convertidas | 1796      | 17,7  |
| Revisadas   | 1075      | 10,6  |

### Detalhado

| Título                             | Páginas | Localizado | Scan | OCR  | EPUB | Revisado |
| ---------------------------------- | ------- | ---------- | ---- | ---- | ---- | -------- |
| **827 Era Galáctica**              | 234     | ✅          | ✅    | ✅    | ✅    | 200      |
| **A Terra Tem Espaço**             | 206     | ✅          | ✅    | ✅    |      |          |
| **As Cavernas de Marte**           | 142     | ✅          | ✅    | ✅    |      |          |
| **As Correntes do Espaço**         | 206     | ✅          | ✅    | ✅    |      |          |
| **Caça aos Robôs**                 | 296     | ✅          | ✅    | ✅    |      |          |
| **Despertar dos Deuses**           | 272     | ✅          | ✅    | ✅    |      |          |
| **Fim da Eternidade**              | 248     | ✅          | ✅    | ✅    |      |          |
| **Fundação**                       | 503     | ✅          | ✅    | ✅    |      |          |
| **Fundação II**                    | 372     | ✅          | ✅    | ✅    |      |          |
| **Júpiter à Venda**                | 236     | ✅          | ✅    | ✅    | ✅    | 148      |
| **Nós Robôs**                      | 559     | ✅          | ✅    | ✅    |      |          |
| **Nós, os Marcianos**              | 256     | ✅          | ✅    | ✅    | ✅    | ✅        |
| **O Cair da Noite**                | 378     | ✅          | ✅    | ✅    | ✅    | 347      |
| **O Futuro Começou**               | 470     | ✅          | ✅    | ✅    |      |          |
| **O Grande Sol de Mercúrio**       | 193     | ✅          | ✅    | ✅    |      |          |
| **O Homem Bicentenário**           | 238     | ✅          | ✅    | ✅    | ✅    | 124      |
| **O Robô de Júpiter**              | 142     | ✅          | ✅    | ✅    |      |          |
| **Os Anéis de Saturno**            | 187     | ✅          | ✅    | ✅    |      |          |
| **Os Oceanos de Vênus**            | 190     | ✅          | ✅    | ✅    |      |          |
| **Os Robôs**                       | 264     | ✅          | ✅    | ✅    |      |          |
| **Para Onde Vamos?**               | 374     | ✅          | ✅    | ✅    |      |          |
| **Vigilante das Estrelas**         | 162     | ✅          | ✅    | ✅    |      |          |
| **Essas Estrelas São Nossas**      | 197     | ✅          |      |      |      |          |
| **Guerra dos Homens Alados**       | 224     | ✅          |      |      |      |          |
| **Luz de Outra Dimensão**          | 228     | ✅          | ✅    |      |      |          |
| **250 Séculos Após...**            | 136     | ✅          | ✅    | ✅    |      |          |
| **A Cidade Perdida de Marte**      | 218     | ✅          |      |      |      |          |
| **E de Espaço**                    | 202     | ✅          | ✅    | ✅    |      |          |
| **F de Foguete**                   | 210     | ✅          | ✅    | ✅    |      |          |
| **O Terceiro Planeta**             | 286     | ✅          | ✅    | ✅    |      |          |
| **A Humanidade Artificial**        | 214     | ✅          | ✅    | ✅    |      |          |
| **Cavalo-Marinho no Céu**          | 222     | ✅          | ✅    | ✅    |      |          |
| **O Diabólico Cérebro Eletrônico** | 282     | ✅          |      |      |      |          |
| **Os Homens Moleculares**          | 286     | ✅          | ✅    | ✅    | ✅    |          |
| **O Terror Rithiano**              | 124     | ✅          | ✅    | ✅    |      |          |
| **Os Cérebros Prateados**          | 220     | ✅          | ✅    | ✅    |      |          |
| **Nave Escrava**                   | 168     | ✅          | ✅    | ✅    | ✅    |          |
| **Boneca do Destino**              | 214     | ✅          | ✅    | ✅    |      |          |
| **Cei, o Gigante**                 | 210     | ✅          | ✅    | ✅    |      |          |
| **Venus Mais X**                   | 178     | ✅          | ✅    | ✅    |      |          |
| **A Galáxia Estranha**             | 109     | ✅          | ✅    | ✅    | 87   |          |
| **Exilado do Espaço**              | 126     | ✅          | ✅    | ✅    | ✅    |          |

# Erros encontrados nas edições Hemus:

## 827 Era Galactica

Talvez devida a limitações técnicas na época, faltam várias quebras de cenas. Em alguns casos, no livro, o espaçamento entre cenas é muito parecido com o espaçamento entre linhas. Foram adicionadas novamente de acordo com o texto original.

Na página 63 está escrito

> ...  Schwartz também descobriu que já precisava se barbear. Sua barba não crescia...

Isto não faz muito sentido, e de acordo com o texto original, o correto seria

>  Schwartz também descobriu que já **não** precisava se barbear. Sua barba não crescia.

### Grafia incorreta

Na página 68 temos **quanto** e deveria ser **quando**.

Na página 71 temos **ocm** e deveria ser **com**.

Na página 72 temos **convercer** e deveria ser **convencer**.

Na página 80 temos **especialmento** e deveria ser **especialmente**.

Na página 81 temos **petiu** e deveria ser **repetiu**.

Na página 121 temos **latitute** e deveria ser **latitude**.

Na página 129 temos **crista** e deveria ser **crosta**.

Na página 214 temos **emcolheu** e deveria ser **encolheu**.

Na página 218 temos **intromeu** e deveria ser **intrometeu**.

Na página 229 temos **quator** e deveria ser **quatro**.

## Júpiter à venda

### Uma abelha se importa, página 128

Está faltando e qual número de 1958 de Future foi publicado o "Pobres Imbecis". Foi completado com a informação correta (Fevereiro de 1958).

### Pobres imbecis, página 129

No segundo paragrafo, está escrito "... continha a lista das numerosas **corridas** através das galáxias..." No original temos "... contained the list of the numerous **races** throughout the galaxies... ". Deveria ser "raças" ao invés de "corridas".

### Uma estátua para papai, página 144

No texto original fala "... **No one** who has once tasted...", mas foi traduzido como "... **Qualquer pessoa** que já tenha provado...". Deveria ser "**ninguém**" ou "**nenhuma pessoa**" para fazer sentido.

## Nós, os Marcianos

O texto original foi composto numa época em que não existiam corretores ortográficos e dependia muito do conhecimento da pessoa que estava montando a matriz da página. Haviam também alguns estilos de composição que variavam de pessoa para pessoa e isto podia levar a inconsistências no livro final. Algumas pessoas, por exemplo, na hora de italicizar a última palavra de uma frase, italicizavam também o ponto de  exclamação ou interrogação que fecha a frase. Isto é feita de forma inconsistente neste livro.

Estes são os erros encontrados, embora é plausível que hajam mais.

Os números de página são da edição em português.

### Grafia incorreta

Algumas palavras foram conferidas com o original em inglês para validar o significado.

* **Cincoenta** foi corrigido para **cinquenta** nas páginas 19, 29, 34, 37, 53, 55, 130, 137, 164 e 193.

  Curiosamente na página 35 está grafado como `cinqüenta`, que era o correto para a época.

* **Infernar** foi corrigido para **Infernizar** na página 52.

* **Inconciente** foi corrigido para **inconsciente** na página 178 (embora duas linhas antes tem a palavra `conscientemente` escrito corretamente)

* **Consiente** foi corrigido para **consciente** na página 183.

* **Ehi** foi corrigido para **ei** nas páginas 27, 45, 69, 73, 100, 112 e 233.

* **Concertá-la** foi corrigido para **consertá-la** na página 88.

* **Rotima** foi corrigido para **rotina** na página 214.

* Faltou um travessão na página 230.

* **Sé** foi corrigido para **Só** na página 241.

### Falas com quebra de parágrafo

Em vários páginas do original, temos falas de protagonistas em vários parágrafos seguidos. No original, não há nenhuma indicação de que a fala continua no parágrafo seguinte, mas de acordo com [este link](https://escrevivel.com.br/pontuacao-no-dialogo/) existe a norma de usar aspas duplas para indicar que continua a fala do parágrafo anterior, que são fechadas só no final da fala.

Por exemplo, na página 39 temos:

> Digby estirou a boca num sorriso azedo. — Não é nada agradável ter que explicar a política. Hilder apresentou um projeto para uma comissão que deveria investigar os desperdícios nos vôos espaciais. Acho que três quartos ou até mais da Assembléia queria vetar uma investigação deste tipo, porque redundaria numa inútil e intolerável expansão da burocracia. E é isto mesmo. Por outro lado, como poderíam os legisladores se declararem contrários a uma mera investigação de desperdício? Podería parecer que os próprios deputados estavam se locupletando com o desperdício. Hilder não tem medo de lançar acusações deste tipo. Verdadeiras ou falsas, estas acusações poderíam influenciar os eleitores na próxima eleição. O projeto foi aprovado.
>
> A seguir, surgiu a questão das nomeações para esta comissão. Todos os que eram contrários a Hilder recusaram o encargo, porque significaria uma seqüela de situações embaraçosas. Os que ficassem á margem poderíam ficar a salvo dos ataques de Hilder. O resultado é o seguinte: sou o único membro da comissão abertamente anti-Hilder, e provavelmente não vou ser reeleito.
>
> Sankov falou: — Sinto muito por isto, deputado. Parece mesmo que Marte não tinha todos os amigos que pensávamos. Não queremos perder mais um. Mas o que é que Hilder quer, afinal?

O parágrafo no meio deveria começar com “ e como é o ultimo parágrafo da fala de Digby, terminar com ”, para sabermos que o paragrafo é uma continuação da fala.

Estes sinais foram adicionados de acordo com o texto do original em inglês, nas seguintes páginas da edição em português:

18, 19, 20, 34, 36, 37, 38, 39, 40, 41, 70, 171, 177, 178, 179, 194, 203 e 211

### Nós, os Marcianos..., Capítulo 5 (página 38)

No texto original cita "...all government money is going into rocketry research and space medicine..."

"Rocketry" foi traduzido como "mísseis", quando o correto seria "foguetes".

### Nós os Marcianos..., Capítulo 7 (página 51)

O segundo parágrafo está assim:

> A nave saiu do **burado** raspando e depois subiu uma milha para cima, antes que Swenson conseguisse pará-la.

O original em inglês é:

> The ship scraped up from the pit, then shot into space half a mile before forward jets could bring it to a halt.

Como não existe no dicionário a palavra "burado", acredito que seja "buraco".

### Nós os Marcianos..., Capítulo 8 (página 55)

Temos esta frase:

> Eramos os primeiros humanos a chegar  tão longe, os primeiros a ultrapassar os asteróides a ver Júpiter a olho nu, os primeiros a ver Saturno — assim, como o viam.

No original em inglês, encontramos:

> They were the first humans to penetrate this far, the first to pass the asteroids, the first to see Jupiter like a glowing pebble to the naked eye, the first to see Saturn – like that.

Então está faltando uma vírgula entre "asteróides" e "a ver".

### Nós os Marcianos..., Capítulo 10 (página 64)

Temos a frase:

> ... O gigantesco jato posterior composto voltou a rugir, mas agora estava desacelerado.

No original em inglês é:

> ... The composite jet in the rear began its mighty roaring once again, but now the result was deceleration.

Faz mais sentido usar "desacelerando" no lugar de "desacelerado".

### Nós os marcianos..., Capítulo 11 (página 68)

Falta uma quebra de parágrafo no final de uma fala.

### Mocidade, Capítulo3 (página 89)

No parágrafo:

> O Mercante se agitava com força, mas seus esforços eram inúteis. — Você não consegue de comunicar com ele? — berrou.

Deveria ser "se" no lugar de "de".

### Mocidade, Capítulo 6 (página 99)

No original em inglês temos este parágrafo:

> “Sure, there is. Look at it. See those round things. They’re ports. And you can see the rocket tubes.”

"Rocket" pode ser traduzido como míssil ou foguete. No texto está como míssil, mas foguete faz mais sentido.

### Mocidade, Capítulo 13 (página 121)

Encontramos a mesma situação, onde "rocket blast" foi traduzido como "explosão dos mísseis", quando o mais correto seria "exaustão dos foguetes".

### Nas Profundeza, Capítulo 5 (página 142)

No segundo parágrafo, a palavra "em" está repetido.

### Nas Profundezas, Capítulo 5 (página 148)

O segundo parágrafo, falta uma palavra "se" para manter o sentido do original. Deveria ser:

> Mais uma mente se aproximou de seu hospedeiro. Ficou tão irritado que **se** possuísse uma força física ou se seu hospedeiro estivesse em condições de fazê-lo, teria afastado aquela mente com um murro.

### A Armadilha, Capítulo 3 (página 165)

No quarto parágrafo, ainda foi mantido as aspas da fala do capitão do texto original. Convertido em travessão.

### A Armadilha, Capítulo 6 (página 183)

Na segunda linha, o nome da nave não estavam em itálicos. Corrigido.

### A Armadilha, Capítulo 7 (página 186)

Falta uma letra "o" na palavra "como":

>  *...estabelecimento do Serviço Mnemônico com**o** uma divisão...*

### A Armadilha, Capítulo 8 (página 192)

A última frase "Só faltava aterrar" está usando o verbo incorreto, visto que não é na Terra, mas em Júnior. Corrigido para "pousar".

### A Armadilha, Capítulo 18 (página 222)

A frase "Você acredita saber tudo a respeito do Universo, enquanto eu sei apenas que uma estrela é um corpo celeste que pisca e um ano-luz é um período de tempo muito longo." incorretamente assume que ano-luz é uma medida de tempo. No original temos:

> You know all about that makes the Universe tick and I’m lost completely except that I know that is star is something that twinkles and a light-year is something that’s long.

O correto seria "... e um ano-luz é algo muito longo."

### A Armadilha, Capítulo 19 (página 228)

Faltou um "se":

> ... Pensei que **se** você me visse, me mandaria embora.

### Termos incorretos

Em alguns lugares temos termos incorretos, mas que foram mantidas no texto.

* “Capas polares” no lugar de “calotas polares”

### Parágrafos ausentes

Na página 227 foram omitido 2 parágrafos na tradução entre esses:

> ... os cabos só se dobravam com muita dificuldade e que não era possível quebrá-los. Seu canivete ficou sem gume.
>
> Todos os insetos possuíam duas asas, e as asas pareciam ter plumas....

O texto completo seria:

> ... os cabos só se dobravam com muita dificuldade e que não era possível quebrá-los. Seu canivete ficou sem gume e nem arranhava o cabo.
>
> Os colonos originais, para limpar o terreno, obviamente tiveram que desenterrar a árvore, com raiz e tudo.
>
> Comparado com a Terra, a floresta tinha pouca vida animal. Isto poderia ter sido causado pela matança glacial. Fawkes não sabia.
>
> Todos os insetos possuíam duas asas, e as asas pareciam ter plumas....

## O Cair da Noite

#### Até a quarta geração, página 322

Onde está escrito "... de um reservatório meio **estúpido**." temos no original "... from a **somehow-clogged** reservoir." Deveria ser "**entupido**".

## O Homem Bicentenário

#### Para que vos ocupeis dele, página 97

Fala um travessão antes do paragrafo que começa "Quando a Segunda Lei me obriga...".

#### Estranho no paraíso, página 113

Temos uma hifenização onde repetiu a última sílaba... **Toca-cado** ao invés de **tocado**.

## Os Homens Moleculares

#### O Monstro do Loch Ness, Capítulo 9, Página 248

Tem um travessão extra em "**—** Flora cutucou seu braço." que foi retirado.

#### O Monstro do Loch Ness, Capítulo 9, Página 249

No parágrafo

> — A julgar por como estava encharcado, aposto que deve sentir-se mais frio **de** uma teta de bruxa — observou John.

No lugar de "de", foi corrigido para "que".

## Exilado no Espaço

Na aba, a nave se chama *Spinoza*, mas no primeiro parágrafo, já muda o nome pra *Leibniz*, o nome original.
