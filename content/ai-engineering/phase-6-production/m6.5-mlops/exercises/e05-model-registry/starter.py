class Registry:
    def register(self, name, run_id, metrics):
        raise NotImplementedError

    def stage(self, name, version):
        raise NotImplementedError

    def info(self, name, version):
        raise NotImplementedError

    def promote(self, name, version, stage):
        raise NotImplementedError

    def production(self, name):
        return None

    def history(self, name):
        return []

    def rollback(self, name):
        raise NotImplementedError
