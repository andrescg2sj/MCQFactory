# MCQFactory
LLM-powered MCQ generation tools

This is tool is being developed as a part of a doctoral research.

## Setup

Please see the [Setup instructions in the Wiki](https://github.com/andrescg2sj/MCQFactory/wiki#setup-linux)

## Configure API Key

Before using the application, you will need to write your own OpenAI API key into the file: `config/api_keys.json`.

## Execute

Create some MCQs:

```bash
python -m mcqfactory.experiments.docgensetup expand -l 3 -p chain03
```

They will be created in a folder inside `out/`.

## Other information

Visit our [project website](https://langproc.learninglab.es/) for more information.

Contact: `andrescandido.g at opendeusto dot es`


