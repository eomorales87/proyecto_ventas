from functools import reduce
import csv
from typing import List, Dict
import datetime
import statistics

def read_sales_file(filename: str) -> List[Dict]:
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            sales = []
            for row in reader:
                try:
                    row["cantidad"] = int(row["cantidad"])
                    row["precio_unitario"] = float(row["precio_unitario"])
                    row["fecha"] = datetime.datetime.strptime(row["fecha"], "%Y-%m-%d").date()
                    sales.append(row)
                except Exception as e:
                    print(f"⚠️ Error en fila: {row} - {e}")
            return sales
    except FileNotFoundError:
        print("❌ Archivo no encontrado.")
        return []
    except PermissionError:
        print("❌ Permiso denegado para leer el archivo.")
        return []
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        return []

def process_sales_data(sales_data: List[Dict]) -> Dict:
    categorias = set(map(lambda x: x["categoria"], sales_data))
    total_por_categoria = {
        cat: reduce(lambda acc, x: acc + x["cantidad"] * x["precio_unitario"],
                    filter(lambda x: x["categoria"] == cat, sales_data), 0)
        for cat in categorias
    }

    productos_superiores = list(filter(
        lambda x: x["cantidad"] * x["precio_unitario"] > 200,
        sales_data
    ))

    ventas_por_dia = {}
    for venta in sales_data:
        dia = venta["fecha"]
        total = venta["cantidad"] * venta["precio_unitario"]
        ventas_por_dia.setdefault(dia, []).append(total)
    promedio_diario = {dia: round(statistics.mean(valores), 2) for dia, valores in ventas_por_dia.items()}

    productos = {}
    for venta in sales_data:
        productos[venta["producto"]] = productos.get(venta["producto"], 0) + venta["cantidad"]
    producto_top = max(productos.items(), key=lambda x: x[1])

    return {
        "total_por_categoria": total_por_categoria,
        "productos_superiores": productos_superiores,
        "promedio_diario": promedio_diario,
        "producto_mas_vendido": producto_top
    }

def generate_report(analysis_results: Dict, output_file: str):
    with open(output_file, 'w', encoding='utf-8') as file:
        file.write("Reporte de Ventas\n\n")

        file.write("Total por Categoría:\n")
        for cat, total in analysis_results["total_por_categoria"].items():
            file.write(f"{cat}: ${total:.2f}\n")
        
        file.write("\nProductos con ventas superiores a $200:\n")
        for p in analysis_results["productos_superiores"]:
            file.write(f"{p['producto']} - ${p['cantidad'] * p['precio_unitario']:.2f}\n")

        file.write("\nPromedio de Ventas por Día:\n")
        for dia, promedio in analysis_results["promedio_diario"].items():
            file.write(f"{dia}: ${promedio:.2f}\n")

        file.write("\nProducto Más Vendido:\n")
        file.write(f"{analysis_results['producto_mas_vendido'][0]} con {analysis_results['producto_mas_vendido'][1]} unidades\n")

def main():
    try:
        filename = "ventas_validas.csv"
        sales_data = read_sales_file(filename)
        if sales_data:
            analysis_results = process_sales_data(sales_data)
            generate_report(analysis_results, "reporte_ventas.txt")
            print("✅ Reporte generado con éxito.")
    except Exception as e:
        print(f"❌ Error en ejecución: {e}")

if __name__ == "__main__":
    main()