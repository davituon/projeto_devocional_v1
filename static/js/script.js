// DEPURAÇÃO: Console personalizado
function logDepuracao(mensagem, tipo = 'info') {
    const consoleDiv = document.getElementById('console-output');
    if (consoleDiv) {
        const timestamp = new Date().toLocaleTimeString();
        const linha = `<div class="log-${tipo}">[${timestamp}] ${mensagem}</div>`;
        consoleDiv.innerHTML += linha;
    }
    
    // Também log no console do navegador
    if (tipo === 'erro') console.error(mensagem);
    else if (tipo === 'aviso') console.warn(mensagem);
    else console.log(mensagem);
}

// Validação em tempo real
document.querySelectorAll('input, textarea').forEach(campo => {
    campo.addEventListener('input', function() {
        const contador = this.nextElementSibling;
        if (contador && contador.classList.contains('contador')) {
            contador.textContent = `${this.value.length}/${this.maxLength}`;
            
            // DEPURAÇÃO: Alerta visual para limite
            if (this.value.length > this.maxLength * 0.9) {
                contador.style.color = 'red';
                logDepuracao(`Campo "${this.name}" próximo do limite`, 'aviso');
            } else {
                contador.style.color = 'gray';
            }
        }
    });
});

// Envio do formulário com validação
document.getElementById('form-devocional')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    
    // DEPURAÇÃO: Log dos dados antes de enviar
    const formData = new FormData(this);
    const dados = Object.fromEntries(formData);
    logDepuracao('Enviando dados: ' + JSON.stringify(dados, null, 2));
    
    // Validação client-side
    if (!dados.tema.trim()) {
        mostrarErro('tema', 'Tema é obrigatório');
        logDepuracao('Validação falhou: tema vazio', 'erro');
        return;
    }
    
    // Mostrar loading
    const btnSubmit = this.querySelector('.btn-principal');
    const textoOriginal = btnSubmit.textContent;
    btnSubmit.textContent = 'Salvando...';
    btnSubmit.disabled = true;
    
    try {
        // DEPURAÇÃO: Medir tempo de resposta
        const inicio = performance.now();
        
        const response = await fetch('/salvar', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: new URLSearchParams(dados)
        });
        
        const tempo = performance.now() - inicio;
        logDepuracao(`Resposta recebida em ${tempo.toFixed(2)}ms`);
        
        const resultado = await response.json();
        
        if (resultado.sucesso) {
            logDepuracao('✅ Devocional salvo com ID: ' + resultado.id);
            mostrarMensagem('success', resultado.mensagem);
            
            // Redirecionar para visualização
            setTimeout(() => {
                window.location.href = `/devocional/${resultado.id}`;
            }, 1500);
            
        } else {
            logDepuracao('❌ Erro: ' + resultado.erro, 'erro');
            mostrarMensagem('error', resultado.erro || 'Erro ao salvar');
        }
        
    } catch (erro) {
        // DEPURAÇÃO: Capturar erros de rede
        logDepuracao('❌ Erro de rede: ' + erro.message, 'erro');
        mostrarMensagem('error', 'Erro de conexão. Verifique o console.');
        
    } finally {
        btnSubmit.textContent = textoOriginal;
        btnSubmit.disabled = false;
    }
});

// Funções auxiliares de depuração
function mostrarErro(campoId, mensagem) {
    const erroDiv = document.getElementById(`erro-${campoId}`);
    if (erroDiv) {
        erroDiv.textContent = mensagem;
        erroDiv.style.display = 'block';
    }
}

function mostrarMensagem(tipo, texto) {
    const div = document.getElementById('mensagens');
    if (div) {
        div.innerHTML = `<div class="mensagem ${tipo}">${texto}</div>`;
        setTimeout(() => div.innerHTML = '', 5000);
    }
}

// DEPURAÇÃO: Função para testar casos de borda
function testarValidacao() {
    logDepuracao('=== TESTE DE VALIDAÇÃO INICIADO ===', 'aviso');
    
    // Teste 1: Campos vazios
    const temaField = document.getElementById('tema');
    const versiculoField = document.getElementById('versiculo');
    if (temaField) temaField.value = '';
    if (versiculoField) versiculoField.value = '';
    logDepuracao('Teste 1: Campos obrigatórios vazios');
    
    // Teste 2: Texto muito longo
    const mensagemField = document.getElementById('mensagem');
    if (mensagemField) mensagemField.value = 'A'.repeat(1300);
    logDepuracao('Teste 2: Texto excede limite (1300 chars)');
    
    // Teste 3: Caracteres especiais
    const refField = document.getElementById('ref');
    if (refField) refField.value = 'João 3:16 <script>alert("xss")</script>';
    logDepuracao('Teste 3: Tentativa de XSS');
    
    logDepuracao('=== TESTE CONCLUÍDO - Verifique validações ===', 'aviso');
}

function limparFormulario() {
    if (confirm('Tem certeza que deseja limpar todo o formulário?')) {
        document.getElementById('form-devocional').reset();
        document.querySelectorAll('.contador').forEach(c => c.textContent = '0/...');
        logDepuracao('Formulário limpo');
    }
}

function limparConsole() {
    const consoleDiv = document.getElementById('console-output');
    if (consoleDiv) consoleDiv.innerHTML = '';
}

// Inicialização
document.addEventListener('DOMContentLoaded', () => {
    logDepuracao('Página carregada e scripts inicializados');
});