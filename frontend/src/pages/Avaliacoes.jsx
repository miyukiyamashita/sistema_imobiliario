import { useEffect, useState } from "react";
import { Field } from "../components/Layout";
import { apiRequest } from "../services/api";

export default function Avaliacoes({ token }) {
  const [avaliacoes, setAvaliacoes] = useState([]);
  const [visitasElegiveis, setVisitasElegiveis] = useState([]);
  const [carregando, setCarregando] = useState(true);
  const [enviando, setEnviando] = useState(false);
  const [erro, setErro] = useState("");
  const [sucesso, setSucesso] = useState("");

  const [visitaId, setVisitaId] = useState("");
  const [nota, setNota] = useState(5);
  const [comentario, setComentario] = useState("");

  async function carregarDados() {
    setCarregando(true);
    setErro("");
    try {
      const [minhasAvaliacoes, minhasVisitas] = await Promise.all([
        apiRequest("/avaliacoes/minhas", {}, token),
        apiRequest("/solicitacoes-visita/minhas", {}, token),
      ]);

      setAvaliacoes(minhasAvaliacoes);
      const avaliadasIds = new Set(minhasAvaliacoes.map((a) => a.visita_id));
      const disponiveis = minhasVisitas.filter(
        (v) =>
          (v.status === "REALIZADA" || v.status === "CONFIRMADA") &&
          !avaliadasIds.has(v.id)
      );
      setVisitasElegiveis(disponiveis);
      if (disponiveis.length > 0 && !visitaId) {
        setVisitaId(String(disponiveis[0].id));
      }
    } catch (e) {
      setErro(e.message);
    } finally {
      setCarregando(false);
    }
  }

  useEffect(() => {
    if (token && token !== "demo-token") {
      carregarDados();
    }
  }, [token]);

  async function enviarAvaliacao(e) {
    e.preventDefault();
    setErro("");
    setSucesso("");

    if (!visitaId) {
      setErro("Selecione uma visita para avaliar.");
      return;
    }

    setEnviando(true);
    try {
      await apiRequest(
        "/avaliacoes/",
        {
          method: "POST",
          body: {
            visita_id: Number(visitaId),
            nota: Number(nota),
            comentario: comentario.trim() || null,
          },
        },
        token
      );
      setSucesso("Avaliação registrada com sucesso! Obrigado pelo seu feedback.");
      setVisitaId("");
      setNota(5);
      setComentario("");
      await carregarDados();
    } catch (err) {
      setErro(err.message);
    } finally {
      setEnviando(false);
    }
  }

  return (
    <div className="space-y-7">
      {erro && (
        <div role="alert" className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {erro}
        </div>
      )}
      {sucesso && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800">
          {sucesso}
        </div>
      )}

      <form
        onSubmit={enviarAvaliacao}
        className="rounded-2xl border border-slate-200 bg-white p-6 space-y-5"
      >
        <div>
          <h2 className="text-lg font-bold text-slate-900">Avaliar Visita Realizada</h2>
          <p className="text-xs text-slate-500 mt-1">
            Compartilhe sua experiência sobre o atendimento e o imóvel visitado (nota de 1 a 5).
          </p>
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Visita *">
            <select
              className="input"
              value={visitaId}
              onChange={(e) => setVisitaId(e.target.value)}
              required
            >
              <option value="">
                {visitasElegiveis.length
                  ? "Selecione uma visita..."
                  : "Nenhuma visita pendente de avaliação"}
              </option>
              {visitasElegiveis.map((v) => (
                <option key={v.id} value={v.id}>
                  Visita #{v.id} · Imóvel #{v.imovel_id} ({v.data_visita} às {v.horario_visita}) - {v.status}
                </option>
              ))}
            </select>
          </Field>

          <Field label="Nota (1 a 5 estrelas) *">
            <div className="flex items-center gap-2 pt-1">
              {[1, 2, 3, 4, 5].map((valor) => (
                <button
                  key={valor}
                  type="button"
                  onClick={() => setNota(valor)}
                  className={`h-10 w-10 rounded-xl border text-sm font-bold transition ${
                    nota >= valor
                      ? "border-amber-400 bg-amber-50 text-amber-600"
                      : "border-slate-200 bg-white text-slate-400"
                  }`}
                >
                  ★ {valor}
                </button>
              ))}
            </div>
          </Field>
        </div>

        <Field label="Comentário (opcional)">
          <textarea
            rows={3}
            className="input"
            value={comentario}
            onChange={(e) => setComentario(e.target.value)}
            placeholder="Conte como foi a visita, pontualidade do corretor e estado do imóvel..."
          />
        </Field>

        <div className="flex justify-end">
          <button type="submit" disabled={enviando} className="btn-primary">
            {enviando ? "Enviando..." : "Enviar Avaliação"}
          </button>
        </div>
      </form>

      <div className="rounded-2xl border border-slate-200 bg-white p-6">
        <h3 className="font-bold text-slate-900">Minhas Avaliações</h3>
        <p className="mt-1 text-xs text-slate-400 mb-4">
          Avaliações já registradas por você
        </p>

        {carregando ? (
          <p className="text-sm text-slate-500">Carregando avaliações...</p>
        ) : avaliacoes.length === 0 ? (
          <p className="text-sm text-slate-500">Você ainda não avaliou nenhuma visita.</p>
        ) : (
          <div className="space-y-3">
            {avaliacoes.map((av) => (
              <div
                key={av.id}
                className="rounded-xl border border-slate-100 bg-slate-50 p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2"
              >
                <div>
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-bold text-slate-800">
                      Visita #{av.visita_id} · Imóvel #{av.imovel_id}
                    </span>
                    <span className="rounded-full bg-amber-100 px-2.5 py-0.5 text-xs font-bold text-amber-700">
                      {"★".repeat(av.nota)}{"☆".repeat(5 - av.nota)} ({av.nota}/5)
                    </span>
                  </div>
                  {av.comentario && (
                    <p className="mt-1.5 text-sm text-slate-600">{av.comentario}</p>
                  )}
                </div>
                <span className="text-xs text-slate-400">
                  {new Date(av.criado_em).toLocaleDateString("pt-BR")}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}