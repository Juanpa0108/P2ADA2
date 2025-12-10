"""
MinPol - Utilidades para Minimización de Polarización
Análisis de Algoritmos II - 2025

Este script proporciona funciones para:
- Convertir archivos .txt a .dzn
- Ejecutar MiniZinc desde Python
- Parsear resultados
- Generar reportes
"""

import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple
import json


class MinPolData:
    """Clase para manejar datos del problema MinPol"""
    
    def __init__(self):
        self.n = 0
        self.m = 0
        self.p = []
        self.v = []
        self.s = []
        self.ct = 0.0
        self.maxMovs = 0.0
    
    def load_from_txt(self, filepath: str) -> None:
        """Carga datos desde archivo .txt"""
        with open(filepath, 'r') as f:
            lines = [line.strip() for line in f.readlines()]
        
        self.n = int(lines[0])
        self.m = int(lines[1])
        self.p = [int(x) for x in lines[2].split(',')]
        self.v = [float(x) for x in lines[3].split(',')]
        
        self.s = []
        for i in range(self.m):
            resistances = [int(x) for x in lines[4 + i].split(',')]
            self.s.append(resistances)
        
        self.ct = float(lines[4 + self.m])
        self.maxMovs = float(lines[5 + self.m])
    
    def save_to_dzn(self, filepath: str) -> None:
        """Guarda datos en formato .dzn para MiniZinc"""
        with open(filepath, 'w') as f:
            f.write(f"% Archivo generado automáticamente\n\n")
            f.write(f"n = {self.n};\n")
            f.write(f"m = {self.m};\n")
            f.write(f"p = [{', '.join(map(str, self.p))}];\n")
            f.write(f"v = [{', '.join(map(str, self.v))}];\n\n")
            
            f.write(f"% Matriz de resistencias\n")
            f.write(f"s = [")
            for i, resistances in enumerate(self.s):
                f.write(f"|{', '.join(map(str, resistances))} ")
                if i < len(self.s) - 1:
                    f.write("|\n     ")
                else:
                    f.write("|")
            f.write("];\n\n")
            
            f.write(f"ct = {self.ct};\n")
            f.write(f"maxMovs = {self.maxMovs};\n")
    
    def validate(self) -> Tuple[bool, List[str]]:
        """Valida la consistencia de los datos"""
        errors = []
        
        # Verificar que la suma de p sea igual a n
        if sum(self.p) != self.n:
            errors.append(f"La suma de p ({sum(self.p)}) no es igual a n ({self.n})")
        
        # Verificar longitudes
        if len(self.p) != self.m:
            errors.append(f"Longitud de p ({len(self.p)}) no coincide con m ({self.m})")
        
        if len(self.v) != self.m:
            errors.append(f"Longitud de v ({len(self.v)}) no coincide con m ({self.m})")
        
        if len(self.s) != self.m:
            errors.append(f"Filas de s ({len(self.s)}) no coincide con m ({self.m})")
        
        # Verificar que cada s[i] tenga 3 elementos
        for i, resistances in enumerate(self.s):
            if len(resistances) != 3:
                errors.append(f"s[{i}] tiene {len(resistances)} elementos, esperado 3")
            
            # Verificar que la suma de resistencias no exceda p[i]
            if sum(resistances) > self.p[i]:
                errors.append(f"Suma de resistencias en opinión {i+1} ({sum(resistances)}) "
                            f"excede p[{i}] ({self.p[i]})")
        
        # Verificar rango de valores
        for i, val in enumerate(self.v):
            if not (0 <= val <= 1):
                errors.append(f"v[{i}] = {val} está fuera del rango [0, 1]")
        
        # Verificar valores positivos
        if self.ct < 0:
            errors.append(f"ct debe ser no negativo, valor: {self.ct}")
        
        if self.maxMovs < 0:
            errors.append(f"maxMovs debe ser no negativo, valor: {self.maxMovs}")
        
        return len(errors) == 0, errors
    
    def calculate_initial_polarization(self) -> float:
        """Calcula la polarización inicial"""
        # Crear lista expandida de valores
        expanded = []
        for i, count in enumerate(self.p):
            expanded.extend([self.v[i]] * count)
        
        # Calcular mediana
        expanded.sort()
        n = len(expanded)
        if n % 2 == 1:
            median = expanded[n // 2]
        else:
            median = (expanded[n // 2 - 1] + expanded[n // 2]) / 2
        
        # Calcular polarización
        polarization = 0.0
        for i, count in enumerate(self.p):
            polarization += count * abs(self.v[i] - median)
        
        return polarization
    
    def print_summary(self) -> None:
        """Imprime un resumen de los datos"""
        print("=" * 50)
        print("RESUMEN DE DATOS - MinPol")
        print("=" * 50)
        print(f"Población total: {self.n} personas")
        print(f"Número de opiniones: {self.m}")
        print(f"Distribución inicial: {self.p}")
        print(f"Valores de opiniones: {[f'{v:.3f}' for v in self.v]}")
        print(f"Costo máximo permitido: {self.ct}")
        print(f"Movimientos máximos: {self.maxMovs}")
        print(f"\nPolarización inicial: {self.calculate_initial_polarization():.3f}")
        print("\nMatriz de Resistencias:")
        print("Opinión | Baja | Media | Alta")
        print("-" * 35)
        for i, resistances in enumerate(self.s):
            print(f"   {i+1}    |  {resistances[0]:2d}  |  {resistances[1]:2d}   |  {resistances[2]:2d}")
        print("=" * 50)


class MinZincRunner:
    """Clase para ejecutar MiniZinc desde Python"""
    
    def __init__(self, minizinc_path: str = "minizinc"):
        self.minizinc_path = minizinc_path
    
    def check_installation(self) -> bool:
        """Verifica si MiniZinc está instalado"""
        try:
            result = subprocess.run(
                [self.minizinc_path, "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception as e:
            print(f"Error al verificar MiniZinc: {e}")
            return False
    
    def solve(self, model_file: str, data_file: str, 
              solver: str = "gecode", timeout: int = 300) -> Dict:
        """
        Ejecuta MiniZinc y retorna los resultados
        
        Args:
            model_file: ruta al archivo .mzn
            data_file: ruta al archivo .dzn
            solver: solver a usar (gecode, chuffed, etc.)
            timeout: tiempo máximo en segundos
        
        Returns:
            Dict con los resultados
        """
        command = [
            self.minizinc_path,
            "--solver", solver,
            "--time-limit", str(timeout * 1000),  # MiniZinc usa milisegundos
            model_file,
            data_file
        ]
        
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=timeout + 10
            )
            
            return {
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "command": " ".join(command)
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "output": "",
                "error": f"Timeout después de {timeout} segundos",
                "command": " ".join(command)
            }
        except Exception as e:
            return {
                "success": False,
                "output": "",
                "error": str(e),
                "command": " ".join(command)
            }


def convert_txt_to_dzn(txt_file: str, dzn_file: str) -> bool:
    """
    Convierte un archivo .txt a .dzn
    
    Args:
        txt_file: ruta del archivo de entrada .txt
        dzn_file: ruta del archivo de salida .dzn
    
    Returns:
        True si la conversión fue exitosa
    """
    try:
        data = MinPolData()
        data.load_from_txt(txt_file)
        
        # Validar datos
        valid, errors = data.validate()
        if not valid:
            print("❌ Errores de validación:")
            for error in errors:
                print(f"  - {error}")
            return False
        
        # Guardar archivo .dzn
        data.save_to_dzn(dzn_file)
        
        # Mostrar resumen
        data.print_summary()
        
        print(f"\n✅ Archivo .dzn generado exitosamente: {dzn_file}")
        return True
        
    except Exception as e:
        print(f"❌ Error al convertir archivo: {e}")
        return False


def main():
    """Función principal del script"""
    print("=" * 60)
    print("MinPol - Utilidades para Minimización de Polarización")
    print("=" * 60)
    print()
    
    if len(sys.argv) < 2:
        print("Uso:")
        print("  python minipol_utils.py convert <archivo.txt> [salida.dzn]")
        print("  python minipol_utils.py solve <modelo.mzn> <datos.dzn>")
        print("  python minipol_utils.py validate <archivo.txt>")
        print()
        return
    
    command = sys.argv[1]
    
    if command == "convert":
        if len(sys.argv) < 3:
            print("❌ Falta especificar el archivo .txt")
            return
        
        txt_file = sys.argv[2]
        dzn_file = sys.argv[3] if len(sys.argv) > 3 else "DatosProyecto.dzn"
        
        convert_txt_to_dzn(txt_file, dzn_file)
    
    elif command == "solve":
        if len(sys.argv) < 4:
            print("❌ Faltan argumentos: modelo.mzn y datos.dzn")
            return
        
        model_file = sys.argv[2]
        data_file = sys.argv[3]
        
        runner = MinZincRunner()
        
        if not runner.check_installation():
            print("❌ MiniZinc no está instalado o no está en el PATH")
            return
        
        print(f"🔄 Ejecutando MiniZinc...")
        print(f"   Modelo: {model_file}")
        print(f"   Datos: {data_file}")
        print()
        
        result = runner.solve(model_file, data_file)
        
        if result["success"]:
            print("✅ Ejecución exitosa!")
            print()
            print("RESULTADOS:")
            print("=" * 60)
            print(result["output"])
        else:
            print("❌ Error en la ejecución:")
            print(result["error"])
    
    elif command == "validate":
        if len(sys.argv) < 3:
            print("❌ Falta especificar el archivo .txt")
            return
        
        txt_file = sys.argv[2]
        
        try:
            data = MinPolData()
            data.load_from_txt(txt_file)
            
            valid, errors = data.validate()
            
            if valid:
                print("✅ Validación exitosa!")
                data.print_summary()
            else:
                print("❌ Errores de validación:")
                for error in errors:
                    print(f"  - {error}")
        
        except Exception as e:
            print(f"❌ Error al validar archivo: {e}")
    
    else:
        print(f"❌ Comando desconocido: {command}")
        print("Comandos válidos: convert, solve, validate")


if __name__ == "__main__":
    main()