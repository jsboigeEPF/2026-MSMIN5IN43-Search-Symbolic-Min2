// Offline converter using llama.cpp common library, build 12774 / 171527522.
// json.h must come from the SAME build; see docs/JSON_COMPATIBILITY.md.
// No model loading, sampling or HTTP generation is performed.
#include "json.h"
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
std::string json_schema_to_grammar(const common_json &, bool);
int main(int argc, char **argv) {
    if (argc != 2) return 2;
    try {
        std::ifstream file(argv[1]);
        if (!file) return 2;
        std::stringstream source;
        source << file.rdbuf();
        std::cout << json_schema_to_grammar(common_json::parse(source.str()), false);
    } catch (const std::exception &error) {
        std::cerr << error.what() << '\n';
        return 2;
    }
}
