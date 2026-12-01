

class IDCounter:

    def __init__(self, segments=1):
        self.counter = [0]*segments

    def __str__(self):
        return ".".join(map(str, self.counter[::-1]))
    
    def increase(self, value=1):
        self.counter[-1] += value



class IDGenerator:

    def __init__(self):
        self.categories = dict()

    @staticmethod
    def format_id(counters : list):
        return ".".join(map(str,counters))
    

    def gen_id(self, category):
        if category in self.categories:
            self.categories[category][-1] += 1
            return IDGenerator.format_id(self.categories[category])
        self.categories[category] = [0,0]
        return IDGenerator.format_id(self.categories[category])

    def increase(self,category):
        if category in self.categories:
            self.categories[category][0] += 1
            return
        self.categories[category] = [1,0]

    
    def serialize(self):
        return self.categories
    
    def deserialize(self,data : dict):
        self.categories = data
        

def usalistas(a):
    n = map(str,a)
    return "*".join(n)

if __name__ == "__main__":

    idgen = IDGenerator()
    print(idgen.gen_id("question"))

    pass