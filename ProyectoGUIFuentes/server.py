from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import subprocess
import os

app = Flask(__name__, static_folder='.')
CORS(app)  # Permitir CORS

@app.route('/')
def index():
    """Servir el index.html"""
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    """Servir archivos estáticos (CSS, JS, etc.)"""
    return send_from_directory('.', path)

@app.route('/ejecutar', methods=['POST'])
def ejecutar_minizinc():
    """Ejecuta MiniZinc con time limit"""
    try:
        data = request.json
        dzn_content = data.get('dzn_content')
        timeout_seconds = data.get('timeout', 60)
        
        # Guardar .dzn temporal
        with open('temp.dzn', 'w') as f:
            f.write(dzn_content)
        
        print(f"⏳ Ejecutando MiniZinc (timeout: {timeout_seconds}s)...")
        print("=" * 50)
        
        # Ejecutar MiniZinc con time limit
        result = subprocess.run(
            [
                'minizinc',
                '--time-limit', str(timeout_seconds * 1000),
                '--intermediate',
                '../Proyecto.mzn',
                'temp.dzn'
            ],
            capture_output=True,
            text=True,
            timeout=timeout_seconds + 10
        )
        
        # Limpiar archivo temporal
        if os.path.exists('temp.dzn'):
            os.remove('temp.dzn')
        
        if result.returncode == 0 or '----------' in result.stdout:
            print("✅ Ejecución completada")
            print("=" * 50)
            
            output = result.stdout
            if '==========' not in output and '----------' in output:
                output += "\n% NOTA: Timeout alcanzado. Esta es la mejor solución encontrada.\n"
            
            return jsonify({
                'success': True,
                'output': output,
                'error': None
            })
        else:
            print("❌ Error en la ejecución")
            print("=" * 50)
            return jsonify({
                'success': False,
                'output': None,
                'error': result.stderr
            })
            
    except subprocess.TimeoutExpired:
        print("⏰ Timeout alcanzado")
        return jsonify({
            'success': False,
            'output': None,
            'error': f'Timeout: La ejecución superó {timeout_seconds} segundos'
        })
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return jsonify({
            'success': False,
            'output': None,
            'error': str(e)
        })

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 Servidor MinPol iniciado")
    print("=" * 60)
    print("📍 Interfaz web: http://localhost:5000")
    print("📍 API ejecutar: http://localhost:5000/ejecutar")
    print("✅ Listo para recibir peticiones")
    print("=" * 60)
    print("\n👉 Abre tu navegador en: http://localhost:5000\n")
    
    app.run(debug=True, port=5000, host='0.0.0.0')