// T1 offline JSON recognition check for llama.cpp 1.1.0; no model is loaded.
// These internal C++ APIs may change. This helper is not a runtime dependency.
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <sstream>
#include <vector>

struct llama_vocab;
struct llama_grammar;
struct llama_grammar_element;
llama_grammar * llama_grammar_init_impl(
    const llama_vocab *, const char *, const char *, bool,
    const char **, size_t, const int32_t *, size_t);
void llama_grammar_free_impl(llama_grammar *);
void llama_grammar_accept(llama_grammar *, uint32_t);
const std::vector<std::vector<const llama_grammar_element *>> &
llama_grammar_get_stacks(llama_grammar *);

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    std::ifstream file(argv[1]);
    if (!file) return 2;
    std::stringstream source;
    source << file.rdbuf();
    auto grammar = llama_grammar_init_impl(
        nullptr, source.str().c_str(), "root", false, nullptr, 0, nullptr, 0);
    if (!grammar) return 2;

    const std::string input((std::istreambuf_iterator<char>(std::cin)), {});
    bool accepted = true;
    // Inputs use ASCII JSON with Unicode escapes (ensure_ascii=True).
    // Raw UTF-8 recognition is outside this helper's scope.
    for (unsigned char c : input) {
        if (c > 127 || llama_grammar_get_stacks(grammar).empty()) {
            accepted = false;
            break;
        }
        llama_grammar_accept(grammar, c);
    }
    bool complete = false;
    for (const auto &stack : llama_grammar_get_stacks(grammar)) {
        if (stack.empty()) complete = true;
    }
    llama_grammar_free_impl(grammar);
    // 0: accepted; 1: rejected; 2: checker/grammar initialization failure.
    return accepted && complete ? 0 : 1;
}
