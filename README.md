# ASCII Art Video Player

Um player de vídeo em Python que converte vídeo em arte ASCII em tempo real usando webcam ou streaming do YouTube.

## Funcionalidades

- Captura de webcam e reprodução de vídeo em ASCII.
- Suporte a vídeos do YouTube via `yt-dlp`.
- Interface gráfica com `tkinter`.
- Exibição da arte ASCII em uma janela estilo terminal.

## Requisitos

- Python 3.9+ (recomendado)
- Windows, Linux ou macOS com `tkinter` disponível

## Instalação

1. Crie e ative um ambiente virtual (opcional, mas recomendado):

```bash
python -m venv venv
venv\Scripts\activate
```

2. Instale as dependências:

```bash
pip install -r requirements.txt
```

## Uso

Execute o arquivo principal:

```bash
python player.py
```

Na interface, escolha entre:

- `Webcam`: usa a câmera do computador.
- `YouTube`: cole a URL de um vídeo do YouTube e clique em `▶ Iniciar Arte`.

Use `⏹ Cancelar Arte` para parar o processamento e `✖ Fechar` para sair.

## Observações

- A qualidade da arte ASCII depende da resolução do vídeo e do desempenho do computador.
- A conversão é feita em tempo real usando OpenCV e a saída é exibida com fonte monoespaçada.

## Dependências

- `opencv-python`
- `numpy`
- `yt-dlp`
