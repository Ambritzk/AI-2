import random
import copy
import utils

class Level:
    def __init__(self, inputCount, outputCount):
        self.inputCount = inputCount
        self.outputCount = outputCount
        self.inputs = [0] * inputCount
        self.outputs = [0] * outputCount
        self.biases = [0] * outputCount
        self.weights = [[0]*outputCount for i in range(inputCount)]
        Level.randomize(self)
    
    @staticmethod
    def FeedForward(givenInputs, level):
        for i in range(level.inputCount):
            level.inputs[i] = givenInputs[i]
        
        for i in range(level.outputCount):
            sum_val = 0
            for j in range(level.inputCount):
                sum_val += level.inputs[j] * level.weights[j][i]
            
            if sum_val > level.biases[i]:
                level.outputs[i] = 1
            else:
                level.outputs[i] = 0
        return level.outputs

    @staticmethod
    def randomize(level):
        for i in range(level.inputCount):
            for j in range(level.outputCount):
                level.weights[i][j] = random.random() * 2 - 1

        for j in range(len(level.biases)):        
            level.biases[j] = random.random() * 2 - 1


class NeuralNetwork:
    def __init__(self, neuronCounts: list):
        self.levels = []
        for i in range(len(neuronCounts) - 1):
            self.levels.append(Level(neuronCounts[i], neuronCounts[i + 1]))
    
    @staticmethod
    def feedForward(givenInputs, network):
        outputs = Level.FeedForward(givenInputs, network.levels[0])
        for i in range(1, len(network.levels)):
            outputs = Level.FeedForward(outputs, network.levels[i])
        return outputs

    @staticmethod
    def mutate(network, amount=1):
        """Shift weights and biases slightly — each call gets its own random direction."""
        for level in network.levels:
            for i in range(len(level.biases)):
                level.biases[i] = utils.lerp(level.biases[i], random.random() * 2 - 1, amount)
            for i in range(len(level.weights)):
                for j in range(len(level.weights[i])):
                    level.weights[i][j] = utils.lerp(level.weights[i][j], random.random() * 2 - 1, amount)

    @staticmethod
    def copy(network):
        """Return a deep copy of a network so mutations don't affect the original."""
        return copy.deepcopy(network)
