"""What the makers and hosts of the models say. Which models are shown is read from the files in answers/ and data/round2-run.json.
To leave a model out, put its id into LEAVE_OUT, then run: python program/words.py   and execute the notebook again. Tables, chart and text follow."""

LEAVE_OUT = []

READ_ON = "26 December 2026"

# licence of the weights, as the model's own page on Hugging Face said on READ_ON.
ALL_MODELS = [
    {"id": "cloudflare/clef-2", "name": "Clef 2", "maker": "Cloudflare", "licence": "Apache 2.0", "weights": "Cloudflare/clef-2", "host": "Cloudflare"},
    {"id": "baseten/mammoth-1", "name": "Mammoth 1", "maker": "Baseten", "licence": "MIT, base Apache 2.0", "weights": "baselabs/mammoth-1", "host": "Baseten"},
    {"id": "nvidia/nemotron-3.5-decision-8b", "name": "Nemotron 3.5 Decision 8B", "maker": "Nvidia", "licence": "OpenMDW 1.1", "weights": "nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16",
     "host": "DeepInfra", "note": "its base is under Nvidia's Nemotron Open Model License"},
    {"id": "baseten/elephant-1", "name": "Elephant 1", "maker": "Baseten", "licence": "MIT, base Apache 2.0", "weights": "baselabs/elephant-1", "host": "Baseten"},
    {"id": "baseten/groundhog-1", "name": "Groundhog 1", "maker": "Baseten", "licence": "MIT, base Apache 2.0", "weights": "baselabs/groundhog-1", "host": "Baseten"},
    {"id": "cloudflare/clef-omni", "name": "Clef Omni", "maker": "Cloudflare", "licence": "Apache 2.0", "weights": "Cloudflare/clef-omni", "host": "Cloudflare"},
    {"id": "baseten/joey-1", "name": "Joey 1", "maker": "Baseten", "licence": "MIT, base Apache 2.0", "weights": "baselabs/joey-1", "host": "Baseten"},
    {"id": "cloudflare/clef", "name": "Clef", "maker": "Cloudflare", "licence": "Apache 2.0", "weights": "Cloudflare/clef", "host": "Cloudflare"},
    {"id": "cloudflare/clef-flash", "name": "Clef Flash", "maker": "Cloudflare", "licence": "Apache 2.0", "weights": "Cloudflare/clef-flash", "host": "Cloudflare"},
]
# Some first-round answers of these two came from a host that does not allow published benchmarks. None of their first-round answers is in this folder.
NOT_FROM_THE_FIRST_ROUND = ["cloudflare/clef", "cloudflare/clef-flash"]

# name: (link, what the text calls itself, what it says on comparing and publishing)
HOSTS = {
    "Cloudflare": ("https://www.cloudflare.com/terms/", "Self-Serve Subscription Agreement, section 2.2.2. A new version starts on 15 January 2027, with the same words in this section",
                   "Benchmarks are allowed. Who publishes them must give all that is needed to repeat them, and agrees that Cloudflare may benchmark their services and publish that"),
    "Baseten": ("https://www.baseten.co/terms-and-conditions", "Terms and Conditions",
                "I found no rule on benchmarks made by a customer or on publishing results. The service may not be used to build a competing product (4.3). A general clause keeps confidential information, which includes the service, what is publicly available excepted (11.1)"),
    "DeepInfra": ("https://deepinfra.com/terms", "Terms of Service, last modified 15 October 2026",
                  "I found no word on benchmarks or on publishing results. The service may not be used in a way that competes with DeepInfra (11). A general clause keeps non-public information confidential (17). It gives no right to its name or logo (7a). I name it only to say who served the answers"),
}

# not hosts of any answer here, but their words reach them
OTHERS = {
    "OpenRouter, which every call went through": ("https://openrouter.ai/terms", "Terms of Service, last updated 31 August 2026",
                   "I found no ban on comparing. The user must follow the terms of each model and provider (5 and 7). Building a competing service is forbidden (7), and the non-public parts of the service are confidential (14). Attacking models is forbidden, which this is not"),
    "Nvidia, as the maker of Nemotron": ("https://assets.ngc.nvidia.com/products/api-catalog/legal/NVIDIA%20API%20Trial%20Terms%20of%20Service.pdf", "API Trial Terms of Service, version of 19 September 2025, for its own service, which I did not use",
                   "I found no word on benchmarks. No use to build what competes with that service (4.12)"),
}
