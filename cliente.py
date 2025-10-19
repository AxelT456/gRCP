import grpc
import calculator_pb2
import calculator_pb2_grpc
import re

def run():
    # Establece un canal de comunicación con el servidor gRPC
    with grpc.insecure_channel('localhost:50051') as channel:
        stub = calculator_pb2_grpc.CalculatorStub(channel)

        print("Cliente de Calculadora gRPC. Escribe 'salir' para terminar.")
        print("Ejemplo de entrada: 3 + 4 * 2 - 8 / 4 ^ 2")

        while True:
            expression_str = input("> ")
            if expression_str.lower() == 'salir':
                break

            try:
                # Parsear la cadena de entrada en números y operadores
                # Usamos expresiones regulares para encontrar números (incluyendo decimales y negativos) y operadores
                numbers_str = re.findall(r'-?\d+\.?\d*', expression_str)
                operators = re.findall(r'[\+\-\*/\^]', expression_str)

                # Convertir los números de cadena a float
                numbers = [float(num) for num in numbers_str]

                if not numbers:
                    print("Porfavor, introduce una expresión válida.")
                    continue

                request = calculator_pb2.ExpressionRequest(numbers=numbers, operators=operators)

                response = stub.Evaluate(request)
                print(f"Resultado: {response.result}")

            except grpc.RpcError as e:
                print(f"Error del servidor: [{e.code()}] {e.details()}")
            except Exception as e:
                print(f"Error en el cliente: {e}")

if __name__ == '__main__':
    run()