from flask import Flask, render_template, request
import rdflib


app = Flask(__name__, template_folder='templates')


graph = rdflib.Graph()
graph.parse("mmimo5.ttl")


namespaces = {
    "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    "scm": "http://www.semanticweb.org/aleks/ontologies/2025/11/untitled-ontology-2#"
}


def get_filtered_objects(
    age_from: int = 0,
    age_to: int = 100,
    rooms_count: int | None = None,
    build_stage: str = "Сдан",
    square_from: int = 0,
    square_to: int = 1000,
    floor_from: int = 0,
    floor_to: int = 100
):
    qres = graph.query(
        f"""
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        PREFIX scm: <http://www.semanticweb.org/aleks/ontologies/2025/11/untitled-ontology-2/>
        SELECT ?object ?address ?age ?rooms_count ?square ?floor (sum(?score) as ?score_aggr)
        WHERE {{
            ?object rdf:type scm:ОбъектНедвижимости .
            ?object scm:Имеет ?score_obj .
            ?score_obj rdf:type scm:Оценка .
            ?score_obj scm:Значение ?score .
            ?object scm:НаходитсяНа ?addr_obj .
            ?addr_obj scm:Адрес ?address .
            ?object scm:Возраст ?age .
            ?object scm:КоличествоЖилыхКомнат ?rooms_count .
            ?object scm:Площадь ?square .
            ?object scm:СтадияСтроительства ?build_stage .
            ?object scm:Этаж ?floor .
            FILTER (
                ?age >= {age_from}
                && ?age <= {age_to}
                {f"&& ?rooms_count = {rooms_count}" if rooms_count is not None else ""}
                && ?build_stage = "{build_stage}"
                && ?square >= {square_from}
                && ?square <= {square_to}
                && ?floor >= {floor_from}
                && ?floor <= {floor_to}
            )
        }}
        GROUP BY ?object ?address ?age ?rooms_count ?square ?floor
        ORDER BY DESC(?score_aggr)
        """,
        initNs=namespaces
    )

    objects = []
    for row in qres:
        objects.append({
            "object_name": str(row["object"]),
            "address": str(row["address"]),
            "age": str(row["age"]),
            "rooms_count": (str(row["rooms_count"])),
            "square": (str(row["square"])),
            "floor": (str(row["floor"])),
            "score": (str(row["score_aggr"])),
        })
    return objects

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/objects', methods=['POST'])
def display_drugs():
    objects = get_filtered_objects(
        request.form.get('age_from') if request.form.get('age_from') != '' else 0,
        request.form.get('age_to') if request.form.get('age_to') != '' else 100,
        request.form.get('rooms_count') if request.form.get('rooms_count') != '' else None,
        request.form.get('build_stage') if request.form.get('build_stage') != '' else "Сдан",
        request.form.get('square_from') if request.form.get('square_from') != '' else 0,
        request.form.get('square_to') if request.form.get('square_to') != '' else 1000,
        request.form.get('floor_from') if request.form.get('floor_from') != '' else 0,
        request.form.get('floor_to') if request.form.get('floor_to') != '' else 100,
    )
    return render_template('objects.html', objects=objects)

if __name__ == '__main__':
    app.run(debug=True)
