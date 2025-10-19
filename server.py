from concurrent import futures 
import grpc
import calculator_pb2
import calculator_pb2_grpc
import math

class CalculatorServicer(calculator_pb2_grpc.CalculatorServicer):
    """
    Implementación del servicio gRPC Calculator
    """
    def _add(self, a, b):
        return a + b
    
    def _substract(self, a, b):
        return a - b
    
    def _multiply(self, a, b):
        return a * b
    
    def _divide(self, a, b):
        if b == 0:
            raise ValueError("División por cero no permitida")
        return a / b
    
    def _power(self, a, b):
        return math.pow(a, b)
    
    def Evaluate(self, request, context):
        """
        Función de acceso única que evalúa la expresión matemática
        """
        print(f"Recibida petición: Números={request.numbers}, Operadores={request.operators}")

        # 1.- Validación de la estructura de la entrada 
        if len(request.numbers) != len(request.operators) + 1:
            context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
            context.set_details("Expresión inválida: El número de operandos debe ser n y el de operadores n-1")
            return calculator_pb2.ExpressionResponse()
        
        # Copiamos los datos para no modifcar el request original
        numbers = list(request.numbers)
        operators = list(request.operators)

        # Mapeo de operadores a funciones privadas
        op_map = {
            '+': self._add,
            '-': self._substract,
            '*': self._multiply,
            '/': self._divide,
            '^': self._power
        }

        # 2.- Respetar la precedencia de operadores
        try:
            self._process_operators(numbers, operators, ['^'], op_map)
            self._process_operators(numbers, operators, ['*', '/'], op_map)
            self._process_operators(numbers, operators, ['+', '-'], op_map)
        except ValueError as e:
            #Captura de errores (División por cero)
            context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
            context.set_details(str(e))
            return calculator_pb2.ExpressionResponse()
        
        # El resultado final es el único número restante
        final_result = numbers[0]
        print(f"Resultado calculado: {final_result}")
        return calculator_pb2.ExpressionResponse(result=final_result)

    def _process_operators(self, numbers, operators, target_ops, op_map):
        """
        Función auxiliar privada para procesar operadores según su precedencia.
        Modifica las listas 'numbers y 'operators in place
        """
        i=0
        while i < len(operators):
            op = operators[i]
            if op in target_ops:
                func = op_map[op]
                result = func(numbers[i], numbers[i+1])
                # Actualizar las listas
                numbers[i] = result
                del numbers[i+1]
                del operators[i]

                i-=1
            i+=1

def serve():
    """Función para iniciar el servidor gRPC"""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    calculator_pb2_grpc.add_CalculatorServicer_to_server(CalculatorServicer(), server)
    server.add_insecure_port('[::]:50051')
    print("Servidor gRPC iniciado en el puerto 50051")
    server.start()
    server.wait_for_termination()

if __name__ == '__main__':
    serve()