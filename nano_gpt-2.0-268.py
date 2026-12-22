import math
import torch
import torch.nn as nn
from torch.nn import functional as F


class GPTConfig:
    def __init__(self):
        self.block_size = 256   # Максимальная длина контекста
        self.vocab_size = 65    # Размер словаря (например, символьный)
        self.n_layer = 6        # Количество блоков трансформера
        self.n_head = 6         # Количество голов внимания
        self.n_embd = 384       # Размерность вектора эмбеддинга
        self.dropout = 0.2      # Коэффициент регуляризации
        self.bias = False       # Использование смещения в линейных слоях


class CausalSelfAttention(nn.Module):
    def __init__(self, config):
        super().__init__()
        assert config.n_embd % config.n_head == 0

        # Объединенный линейный слой для получения Query, Key, Value за один проход
        self.c_attn = nn.Linear(config.n_embd, 3 * config.n_embd, bias=config.bias)
        # Выходная проекция
        self.c_proj = nn.Linear(config.n_embd, config.n_embd, bias=config.bias)

        self.attn_dropout = nn.Dropout(config.dropout)
        self.resid_dropout = nn.Dropout(config.dropout)
        self.n_head = config.n_head
        self.n_embd = config.n_embd

        # Создание причинно-следственной маски для исключения влияния будущих токенов
        self.register_buffer(
            "bias",
            torch.tril(torch.ones(config.block_size, config.block_size))
            .view(1, 1, config.block_size, config.block_size)
        )

    def forward(self, x):
        B, T, C = x.size()  # Размер батча, длина последовательности, размерность эмбеддинга

        # Вычисляем Q, K, V и разделяем их
        q, k, v = self.c_attn(x).split(self.n_embd, dim=2)

        # Переформатируем тензоры для многоголового режима: (B, T, n_head, head_size) -> (B, n_head, T, head_size)
        k = k.view(B, T, self.n_head, C // self.n_head).transpose(1, 2)
        q = q.view(B, T, self.n_head, C // self.n_head).transpose(1, 2)
        v = v.view(B, T, self.n_head, C // self.n_head).transpose(1, 2)

        # Вычисляем веса внимания через скалярное произведение Query и Key
        att = (q @ k.transpose(-2, -1)) * (1.0 / math.sqrt(k.size(-1)))
        # Применяем маску: заменяем будущие позиции на минус бесконечность
        att = att.masked_fill(self.bias[:, :, :T, :T] == 0, float('-inf'))
        att = F.softmax(att, dim=-1)
        att = self.attn_dropout(att)

        # Взвешиваем векторы Value весами внимания
        y = att @ v
        # Собираем все головы обратно в единый вектор
        y = y.transpose(1, 2).contiguous().view(B, T, C)

        # Выходная проекция и регуляризация
        y = self.resid_dropout(self.c_proj(y))
        return y


class MLP(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.c_fc = nn.Linear(config.n_embd, 4 * config.n_embd, bias=config.bias)
        self.gelu = nn.GELU()
        self.c_proj = nn.Linear(4 * config.n_embd, config.n_embd, bias=config.bias)
        self.dropout = nn.Dropout(config.dropout)

    def forward(self, x):
        x = self.c_fc(x)
        x = self.gelu(x)
        x = self.c_proj(x)
        x = self.dropout(x)
        return x


class Block(nn.Module):
    def __init__(self, config):
        super().__init__()
        # Применяем схему Pre-LN нормализации
        self.ln_1 = nn.LayerNorm(config.n_embd)
        self.attn = CausalSelfAttention(config)
        self.ln_2 = nn.LayerNorm(config.n_embd)
        self.mlp = MLP(config)

    def forward(self, x):
        # Остаточная связь после слоя самообращения
        x = x + self.attn(self.ln_1(x))
        # Остаточная связь после слоя MLP
        x = x + self.mlp(self.ln_2(x))
        return x

class GPT(nn.Module):
    """Сама модель: эмбеддинги, стопка блоков и проекция обратно в словарь."""

    def __init__(self, config):
        super().__init__()
        self.config = config
        # wte — вектор на каждый токен словаря, wpe — на каждую позицию в окне
        self.wte = nn.Embedding(config.vocab_size, config.n_embd)
        self.wpe = nn.Embedding(config.block_size, config.n_embd)
        self.blocks = nn.ModuleList([Block(config) for _ in range(config.n_layer)])
        self.ln_f = nn.LayerNorm(config.n_embd)
        self.lm_head = nn.Linear(config.n_embd, config.vocab_size, bias=False)

    def forward(self, idx, targets=None):
        B, T = idx.size()
        pos = torch.arange(T, device=idx.device)

        x = self.wte(idx) + self.wpe(pos)
        for block in self.blocks:
            x = block(x)
        logits = self.lm_head(self.ln_f(x))

        # На обучении targets — те же токены, сдвинутые на одну позицию вправо.
        # Маска внимания позволяет посчитать потери сразу по всей строке.
        loss = None
        if targets is not None:
            loss = F.cross_entropy(logits.view(-1, logits.size(-1)), targets.view(-1))
        return logits, loss

    @torch.no_grad()
    def generate(self, idx, max_new_tokens, temperature=1.0, top_k=None):
        """Генерация по одному токену: берем логиты последней позиции,
        превращаем в вероятности и дописываем выбранный токен в контекст."""
        for _ in range(max_new_tokens):
            idx_cond = idx[:, -self.config.block_size:]      # контекст не длиннее окна
            logits, _ = self(idx_cond)
            logits = logits[:, -1, :] / temperature          # температура: ниже — предсказуемее

            if top_k is not None:                            # оставляем K лучших вариантов
                threshold = torch.topk(logits, top_k).values[:, -1:]
                logits[logits < threshold] = float("-inf")

            probs = F.softmax(logits, dim=-1)
            idx = torch.cat([idx, torch.multinomial(probs, 1)], dim=1)
        return idx


if __name__ == "__main__":
    config = GPTConfig()
    model = GPT(config)

    # Один шаг обучения на случайных данных
    x = torch.randint(0, config.vocab_size, (4, 16))
    y = torch.randint(0, config.vocab_size, (4, 16))
    logits, loss = model(x, y)
    print("logits:", tuple(logits.shape), "| loss:", round(loss.item(), 3))

    # Генерация 20 токенов
    out = model.generate(torch.zeros((1, 1), dtype=torch.long), 20, temperature=0.8, top_k=10)
    print("сгенерировано:", out[0].tolist())
