# 🌵 Raízes do Nordeste

Sistema de gestão de pedidos e cardápio inspirado na culinária nordestina, desenvolvido em **Python**, com **SQLite3**, **Tkinter** e autenticação via **JWT** para administradores.

---

## 📋 Funcionalidades Principais

### 👤 Fluxo do Cliente
O cliente **não precisa fazer login** — acessa diretamente o sistema e pode:
1. **Explorar Cardápio** → visualizar pratos, preços e promoções.  
2. **Fazer Pedido** → escolher o canal de compra (APP, TOTEM, BALCÃO, PICKUP, WEB).  
3. **Pagamento Simulado (mock)** → enviar dados à API fictícia e receber status (*aprovado*, *recusado*, *pendente*).  
4. **Acompanhar Pedido** → acompanhar o status: *em preparo*, *pronto* ou *entregue*.  
5. **Programa de Fidelização** → acumular 5% do valor em pontos.  
6. **Usar Pontos** → aplicar descontos e benefícios.  
7. **Perfil do Usuário** → consultar histórico, pontos e dados pessoais conforme LGPD.

---

### 🧩 Fluxo do Administrador
O administrador possui autenticação via JWT e acesso completo ao painel:
1. **Login / Autenticação** → acesso seguro com perfil de administrador.  
2. **Gerir Unidades** → cadastrar e editar informações das franquias.  
3. **Configurar Cardápios** → adicionar, remover ou atualizar itens.  
4. **Controle de Estoque** → registrar entrada e saída de produtos.  
5. **Gerenciar Pedidos** → acompanhar status e canal de origem.  
6. **Programa de Fidelização** → monitorar pontos e benefícios concedidos.  
7. **Relatórios e Usuários** → gerar análises de vendas, desempenho e perfis.  
8. **Integração Pagamento Mock** → simular transações e validar respostas da API.

---

## 🛠️ Tecnologias Utilizadas
- **Python 3**
- **SQLite3** (banco de dados local)
- **Tkinter** (interface gráfica)
- **Hashlib / JWT** (criptografia e autenticação)
- **Datetime / Random** (gerenciamento de tokens e simulações)

---

## 🚀 Como Executar
1. Clone este repositório:
   ```bash
   git clone https://github.com/Wendesonsouza/ra-zes-do-nordeste-.git
